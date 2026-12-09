"""Risk models: temperature-excursion and alarm forecasts plus an anomaly score.

For each horizon h (default 6, 12, 24 hours) two gradient-boosting classifiers are trained:
  exc_h    will a sustained temperature excursion start within h hours?
  alarm_h  will a new alarm be raised within h hours?
An IsolationForest adds an unsupervised "this container looks unlike the others" score that
needs no labels, so it still works on brand-new fleets or fault types.

Evaluation always splits BY CONTAINER (never by row), because neighbouring rows of one
trip are almost identical and a row-wise split would look far better than reality.
"""
from __future__ import annotations

import warnings
from dataclasses import dataclass, field
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import average_precision_score, precision_recall_curve, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .features import FeatureConfig, build_frame, feature_columns
from .i18n import language, t
from .schema import ContainerLog

ANOMALY_FEATURES = [
    "err_ctrl_mean6", "err_ctrl_std6", "err_ctrl_slope6", "delta_air_mean6", "delta_air_trend",
    "amb_minus_sp", "rel_current_a_6", "rel_current_a_24", "rel_suction_press_6", "rel_discharge_press_6",
    "rel_freq_6", "alarm_24h",
]

EXPLAIN_KEYS = [
    "err_ctrl", "err_ctrl_mean6", "err_ctrl_slope6", "delta_air_mean6", "delta_air_trend", "rel_current_a_6",
    "rel_suction_press_6", "rel_discharge_press_6", "rel_freq_6", "alarm_24h", "err_ctrl_std6",
]

LEVELS = ["LOW", "MEDIUM", "HIGH"]


def _targets(cfg: FeatureConfig):
    return [(k, h) for k in ("exc", "alarm") for h in cfg.horizons_h]


def _train_mask(frame: pd.DataFrame, kind: str, label: str, horizon_h: int) -> pd.Series:
    m = frame[label].notna() & frame["valid"]
    if kind == "exc":
        m &= ~frame["exc_now"] & ~frame["masked"]
    else:
        # predict the first alarm after a quiet spell; a container already alarming is handled by rule
        m &= frame["hours_since_alarm"] >= horizon_h
    return m


def _new_clf(seed: int) -> HistGradientBoostingClassifier:
    return HistGradientBoostingClassifier(
        max_iter=200, learning_rate=0.06, max_depth=5, min_samples_leaf=40,
        l2_regularization=1.0, early_stopping=False, random_state=seed,
    )


def _achieved(y: np.ndarray, p: np.ndarray, thr: float) -> dict:
    """Out-of-container precision / recall / share of rows alerted at a threshold."""
    a = p >= thr
    tp = float((a & (y == 1)).sum())
    return {
        "precision": tp / a.sum() if a.sum() else float("nan"),
        "recall": tp / max(1.0, float((y == 1).sum())),
        "alert_share": float(a.mean()),
    }


@dataclass
class ReeferRiskModel:
    cfg: FeatureConfig = field(default_factory=FeatureConfig)
    random_state: int = 0
    min_positive_rows: int = 30
    watch_prob: float = 0.10  # MEDIUM: >= 10 % chance of the event within the horizon
    alert_prob: float = 0.40  # HIGH:   >= 40 %
    clfs: dict = field(default_factory=dict)
    calibrators: dict = field(default_factory=dict)
    thresholds: dict = field(default_factory=dict)
    feature_names: list = field(default_factory=list)
    anomaly: object = None
    anomaly_cols: list = field(default_factory=list)
    anomaly_ref: np.ndarray | None = None
    baseline: dict = field(default_factory=dict)
    report: dict = field(default_factory=dict)
    skipped: dict = field(default_factory=dict)

    # ------------------------------------------------------------------ training
    def fit(self, frames: list[pd.DataFrame], n_splits: int = 5) -> "ReeferRiskModel":
        data = pd.concat(frames, ignore_index=False)
        data["_row"] = np.arange(len(data))
        self.feature_names = feature_columns(data.drop(columns="_row"))
        feats = self.feature_names
        groups = data["container_id"].to_numpy()
        n_groups = len(np.unique(groups))
        oof_all: dict[str, np.ndarray] = {}
        rep: dict = {"n_containers": int(n_groups), "n_rows": int(len(data)), "targets": {}}

        for kind, h in _targets(self.cfg):
            label = f"y_{kind}_{h}"
            key = f"{kind}_{h}"
            mask = _train_mask(data, kind, label, h).to_numpy()
            y = data.loc[mask, label].to_numpy().astype(int)
            g = groups[mask]
            pos_groups = len(np.unique(g[y == 1])) if y.sum() else 0
            if y.sum() < self.min_positive_rows or pos_groups < 3 or (len(y) - y.sum()) < self.min_positive_rows:
                self.skipped[key] = f"only {int(y.sum())} positive rows in {pos_groups} containers"
                continue
            X = data.loc[mask, feats]
            splits = min(n_splits, pos_groups, len(np.unique(g)))
            oof = np.full(len(y), np.nan)
            if splits >= 2:
                cv = StratifiedGroupKFold(n_splits=splits, shuffle=True, random_state=self.random_state)
                for tr, te in cv.split(X, y, g):
                    if y[tr].sum() == 0:
                        continue
                    clf = _new_clf(self.random_state).fit(X.iloc[tr], y[tr])
                    oof[te] = clf.predict_proba(X.iloc[te])[:, 1]
            ok = ~np.isnan(oof)
            entry = {"rows": int(len(y)), "positives": int(y.sum()), "prevalence": float(y.mean()), "containers_with_positives": int(pos_groups)}
            if ok.sum() and len(np.unique(y[ok])) == 2:
                entry["roc_auc"] = float(roc_auc_score(y[ok], oof[ok]))
                entry["avg_precision"] = float(average_precision_score(y[ok], oof[ok]))
                # Boosted trees are over-confident on unseen containers, so map raw scores to
                # honest probabilities using the out-of-container predictions.
                iso = IsotonicRegression(y_min=0.0, y_max=1.0, out_of_bounds="clip").fit(oof[ok], y[ok])
                self.calibrators[key] = iso
                oof = np.where(ok, iso.predict(np.where(ok, oof, 0.0)), np.nan)
                thr = {"medium": self.watch_prob, "high": self.alert_prob}
                for lvl, tag in (("medium", "watch"), ("high", "alert")):
                    for k, v in _achieved(y[ok], oof[ok], thr[lvl]).items():
                        entry[f"{tag}_{k}"] = v
            else:
                thr = {"medium": self.watch_prob, "high": self.alert_prob}
            self.thresholds[key] = thr
            full = np.full(len(data), np.nan)
            full[np.flatnonzero(mask)] = oof
            oof_all[key] = full
            self.clfs[key] = _new_clf(self.random_state).fit(X, y)
            rep["targets"][key] = entry

        # ---- episode-level view for excursions (does an alert come before the event?)
        for h in self.cfg.horizons_h:
            key = f"exc_{h}"
            if key in oof_all:
                rep["targets"][key].update(self._episode_metrics(data, oof_all[key], self.thresholds[key]["medium"], h))

        # ---- anomaly model
        cols = [c for c in ANOMALY_FEATURES if c in data.columns and data[c].notna().mean() > 0.3]
        self.anomaly_cols = cols
        base_mask = (data["valid"] & ~data["masked"]).to_numpy()
        if len(cols) >= 3 and base_mask.sum() > 200:
            Xa = data.loc[base_mask, cols]
            self.anomaly = make_pipeline(
                SimpleImputer(strategy="median"), StandardScaler(),
                IsolationForest(n_estimators=200, max_samples=2048, random_state=self.random_state),
            ).fit(Xa)
            sc = -self.anomaly.score_samples(Xa)
            self.anomaly_ref = np.sort(sc)
        # robust baseline for explanations: rows that were healthy for the next 24 h
        healthy = base_mask & (data.get(f"y_alarm_{max(self.cfg.horizons_h)}", pd.Series(0, index=data.index)).fillna(1) == 0).to_numpy()
        if healthy.sum() > 50:
            for c in EXPLAIN_KEYS:
                if c in data.columns:
                    v = data.loc[healthy, c].dropna()
                    if len(v) > 20:
                        med = float(v.median())
                        mad = float((v - med).abs().median()) * 1.4826
                        self.baseline[c] = (med, max(mad, 1e-3))
        self.report = rep
        return self

    def _episode_metrics(self, data: pd.DataFrame, oof: np.ndarray, thr: float, h: int) -> dict:
        steps = max(1, int(round(h * 60 / self.cfg.step_minutes)))
        caught = total = 0
        leads = []
        alerts = 0
        rows = 0
        for cid, grp in data.groupby("container_id", sort=False):
            s = oof[grp["_row"].to_numpy()]
            exc = grp["exc_now"].to_numpy()
            onset = np.flatnonzero(exc & ~np.concatenate([[False], exc[:-1]]))
            valid = ~np.isnan(s)
            alerts += int(np.nansum(s[valid] >= thr))
            rows += int(valid.sum())
            cum = np.concatenate([[0], np.cumsum(exc.astype(int))])
            for o in onset:
                lo = max(0, o - steps)
                if cum[o] - cum[lo] > 0:  # not a fresh episode: another excursion ended < h hours earlier
                    continue
                seg = s[lo:o]
                if np.isnan(seg).all():
                    continue
                total += 1
                hit = np.flatnonzero(seg >= thr)
                if len(hit):
                    caught += 1
                    leads.append((len(seg) - hit[0]) * self.cfg.step_minutes / 60.0)
        out = {"episodes": total, "episodes_alerted_in_advance": caught}
        if total:
            out["episode_recall"] = caught / total
        if leads:
            out["median_lead_time_h"] = float(np.median(leads))
        if rows:
            out["alert_row_rate"] = alerts / rows
        return out

    # ------------------------------------------------------------------ inference
    def _level(self, key: str, p: float) -> int:
        t = self.thresholds.get(key)
        if t is None or np.isnan(p):
            return 0
        return 2 if p >= t["high"] else 1 if p >= t["medium"] else 0

    def predict_frame(self, frame: pd.DataFrame) -> pd.DataFrame:
        X = frame.reindex(columns=self.feature_names)
        out = pd.DataFrame(index=frame.index)
        masked = frame["masked"].to_numpy(bool) if "masked" in frame else np.zeros(len(frame), bool)
        since_alarm = frame["hours_since_alarm"].to_numpy() if "hours_since_alarm" in frame else np.full(len(frame), 999.0)
        hold = max(1, int(round(3 * 60 / self.cfg.step_minutes)))  # carry a score over a defrost / short mask
        for kind, h in _targets(self.cfg):
            key = f"{kind}_{h}"
            if key in self.clfs:
                p = self.clfs[key].predict_proba(X)[:, 1]
                if key in self.calibrators:
                    p = self.calibrators[key].predict(p)
                # Only score situations the model was trained on (see _train_mask); anything else is
                # left blank rather than extrapolated: defrost / pull-down for excursions, and
                # "already alarming" for the first-alarm model (the rules below cover those).
                p = np.where(masked, np.nan, p) if kind == "exc" else np.where(since_alarm < h, np.nan, p)
                ser = pd.Series(p, index=frame.index)
                out[f"risk_{key}"] = ser.ffill(limit=hold) if kind == "exc" else ser
            else:
                out[f"risk_{key}"] = np.nan
        if self.anomaly is not None:
            sc = -self.anomaly.score_samples(X.reindex(columns=self.anomaly_cols))
            out["anomaly"] = np.searchsorted(self.anomaly_ref, sc) / len(self.anomaly_ref)
        else:
            out["anomaly"] = np.nan
        levels = np.zeros(len(out), int)
        for key in self.clfs:
            lv = np.array([self._level(key, p) for p in out[f"risk_{key}"]])
            levels = np.maximum(levels, lv)
        levels = np.where(out["anomaly"].to_numpy() >= 0.99, np.maximum(levels, 1), levels)
        # deterministic rules: things that are already happening
        if "alarm_24h" in frame:
            levels = np.where(frame["alarm_24h"].fillna(0).to_numpy() > 0, np.maximum(levels, 1), levels)
        if "alarm_sev3_24h" in frame:
            levels = np.where(frame["alarm_sev3_24h"].fillna(0).to_numpy() > 0, 2, levels)
        if "exc_now" in frame:
            levels = np.where(frame["exc_now"].to_numpy(bool), 2, levels)
        out["level"] = [LEVELS[i] for i in levels]
        return out

    @staticmethod
    def _fmt(col: str, v: float) -> str:
        if col.startswith("rel_"):
            return f"{v * 100:+.0f}%"
        if col == "alarm_24h":
            return f"{v:.0f}"
        return f"{v:+.1f}".replace("-0.0", "+0.0")

    def explain_row(self, row: pd.Series, top: int = 3) -> str:
        scored = []
        for c, (med, mad) in self.baseline.items():
            v = row.get(c)
            if v is None or pd.isna(v):
                continue
            scored.append((abs((v - med) / mad), c, v, med))
        scored.sort(reverse=True)
        parts = [f"{t('ex.' + c)}: {self._fmt(c, v)} ({t('ex.usual')} {self._fmt(c, med)})" for z, c, v, med in scored[:top] if z >= 3.0]
        if bool(row.get("exc_now", False)):
            parts.insert(0, t("ex.exc_now"))
        return "; ".join(parts) if parts else t("ex.none")

    def score_logs(self, logs: list[ContainerLog], extra_languages: tuple[str, ...] = ()):
        """Return (summary table with one row per container, {container_id: timeline}).

        ``extra_languages`` (e.g. ``("es", "en")``) adds ``reasons_es`` / ``reasons_en`` columns so a
        web interface can switch language without scoring again.
        """
        rows, timelines = [], {}
        for lg in logs:
            try:
                fr = build_frame(lg, self.cfg)
            except Exception as exc:  # noqa: BLE001
                msg = f"{type(exc).__name__}: {exc}"
                rows.append({"container_id": lg.container_id, "brand": lg.brand, "level": "NO DATA", "reasons": msg,
                             **{f"reasons_{k}": msg for k in extra_languages}})
                continue
            pred = self.predict_frame(fr)
            keep = ["container_id", "setpoint", "err_ctrl", "exc_now", "masked", "alarm_24h"] + [c for c in ("ambient",) if c in fr]
            tl = pd.concat([fr[keep], pred], axis=1)
            timelines[lg.container_id] = tl
            ok = np.flatnonzero(fr["valid"].to_numpy())
            if len(ok) == 0:
                extra = {}
                for k in extra_languages:
                    with language(k):
                        extra[f"reasons_{k}"] = t("err.no_usable_temp")
                rows.append({"container_id": lg.container_id, "brand": lg.brand, "level": "NO DATA",
                             "reasons": t("err.no_usable_temp"), **extra})
                continue
            i = ok[-1]
            last = pred.iloc[i]
            row = {
                "container_id": lg.container_id,
                "brand": lg.brand,
                "as_of": fr.index[i],
                "trip_hours": round(float(fr["trip_hours"].iloc[i]), 1),
                "setpoint": float(fr["setpoint"].iloc[i]),
                "control_temp_error": round(float(fr["err_ctrl"].iloc[i]), 2),
                "in_excursion_now": bool(fr["exc_now"].iloc[i]),
            }
            for c in pred.columns:
                row[c] = round(float(last[c]), 3) if c not in ("level",) else last[c]
            row["reasons"] = self.explain_row(fr.iloc[i])
            for k in extra_languages:
                with language(k):
                    row[f"reasons_{k}"] = self.explain_row(fr.iloc[i])
            rows.append(row)
        summary = pd.DataFrame(rows)
        if len(summary) and "level" in summary:
            order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2, "NO DATA": 3}
            summary = summary.sort_values("level", key=lambda s: s.map(order), kind="stable").reset_index(drop=True)
        return summary, timelines

    # ------------------------------------------------------------------ persistence
    def save(self, path) -> None:
        joblib.dump(self, path)

    @staticmethod
    def load(path) -> "ReeferRiskModel":
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return joblib.load(path)

    def report_table(self) -> pd.DataFrame:
        rows = []
        for key, e in self.report.get("targets", {}).items():
            rows.append({"target": key, **{k: (round(v, 3) if isinstance(v, float) else v) for k, v in e.items()}})
        return pd.DataFrame(rows)
