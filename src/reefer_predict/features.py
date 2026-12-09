"""Turn a ``ContainerLog`` into a regular time grid of features and labels.

Everything in the feature columns uses only information available at or before the row's
timestamp. Labels look forward and are NaN when the forward window runs past the end of
the log (so unfinished windows are never mistaken for "nothing happened").

Labels (self-supervised from the log itself - no manual tagging needed):
  y_exc_<h>    a sustained temperature excursion is detected within the next h hours
  y_alarm_<h>  a new alarm (severity >= min_alarm_severity) is raised within the next h hours
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd

from .i18n import t
from .schema import ContainerLog, EventType

META_COLS = ["container_id", "brand"]
HELPER_COLS = ["exc_now", "masked", "valid"]


@dataclass
class FeatureConfig:
    step_minutes: int = 60  # common grid shared by all brands
    horizons_h: tuple = (6, 12, 24)
    frozen_below_c: float = -10.0  # setpoint at/below this => frozen cargo, controlled on return air
    tol_chilled_c: float = 2.0  # |control temp - setpoint| beyond this counts as "not right"
    tol_frozen_c: float = 3.0
    min_excursion_steps: int = 2  # must persist this many grid steps
    mask_after_disturbance_h: float = 12.0  # pull-down after trip start / setpoint change / power on
    mask_after_defrost_h: float = 2.0
    baseline_hours: int = 48
    max_gap_steps: int = 3
    min_alarm_severity: int = 2
    hot_c: float = 30.0  # ambient above this counts as heat stress for the condenser/compressor

    def to_dict(self):
        return asdict(self)


def _sph(cfg: FeatureConfig) -> float:
    return 60.0 / cfg.step_minutes


def _w(cfg: FeatureConfig, hours: float) -> int:
    return max(1, int(round(hours * _sph(cfg))))


def _hours_since(flag: np.ndarray, sph: float, cap: float) -> np.ndarray:
    n = len(flag)
    ar = np.arange(n)
    last = np.maximum.accumulate(np.where(flag, ar, -1))
    out = np.where(last >= 0, (ar - last) / sph, cap)
    return np.minimum(out, cap)


def _future_any(x: np.ndarray, h: int) -> np.ndarray:
    """out[t] = 1 if any x[t+1..t+h] is true, NaN when fewer than h future steps exist."""
    n = len(x)
    out = np.full(n, np.nan)
    if n <= h:
        return out
    c = np.concatenate([[0.0], np.cumsum(x.astype(float))])
    t = np.arange(n - h)
    out[t] = ((c[t + h + 1] - c[t + 1]) > 0).astype(float)
    return out


def to_grid(log: ContainerLog, cfg: FeatureConfig) -> pd.DataFrame:
    step = f"{cfg.step_minutes}min"
    r = log.readings
    r = r[~r.index.duplicated(keep="last")].sort_index()
    if r.empty:
        raise ValueError(t("err.no_readings", cid=log.container_id))
    num = r.select_dtypes("number")
    g = num.resample(step).mean()
    if "setpoint" in num:
        g["setpoint"] = num["setpoint"].resample(step).last().ffill()
    core = [c for c in ("supply_temp", "return_temp") if c in g]
    if not core:
        raise ValueError(t("err.needs_temp", cid=log.container_id))
    g["obs"] = num[core].notna().any(axis=1).astype(int).resample(step).sum() > 0
    sensors = [c for c in g.columns if c not in ("setpoint", "obs")]
    g[sensors] = g[sensors].interpolate(limit=cfg.max_gap_steps, limit_area="inside")
    return g


def _event_arrays(log: ContainerLog, idx: pd.DatetimeIndex, cfg: FeatureConfig) -> dict[str, np.ndarray]:
    step = f"{cfg.step_minutes}min"
    ev = log.events
    n = len(idx)

    def counts(mask) -> np.ndarray:
        if ev is None or len(ev) == 0 or not mask.any():
            return np.zeros(n)
        s = pd.Series(1.0, index=pd.DatetimeIndex(ev.loc[mask, "ts"]))
        return s.resample(step).sum().reindex(idx, fill_value=0.0).to_numpy()

    out: dict[str, np.ndarray] = {}
    if ev is None or len(ev) == 0:
        for k in ("alarm", "alarm_any", "alarm_sev3", "alarm_sensor", "alarm_power", "alarm_comp", "alarm_ctrl", "poweroff", "disturb", "defrost_start"):
            out[k] = np.zeros(n)
        out["defrost"] = np.zeros(n, bool)
        out["defrost_end"] = np.zeros(n, bool)
        out["has_defrost"] = False
        return out

    is_alarm = (ev["event_type"] == EventType.ALARM) & ev["active"]
    sev = ev["severity"].to_numpy()
    sub = ev["subsystem"].astype(str)
    out["alarm"] = counts(is_alarm & (ev["severity"] >= cfg.min_alarm_severity))
    out["alarm_any"] = counts(is_alarm & (ev["severity"] >= 1))
    out["alarm_sev3"] = counts(is_alarm & (ev["severity"] >= 3))
    out["alarm_sensor"] = counts(is_alarm & (sub == "sensor"))
    out["alarm_power"] = counts(is_alarm & (sub == "power"))
    out["alarm_comp"] = counts(is_alarm & sub.isin(["compressor", "fc", "fan_heater"]))
    out["alarm_ctrl"] = counts(is_alarm & sub.isin(["control", "defrost"]))
    out["poweroff"] = counts((ev["event_type"] == EventType.POWER_OFF) | (is_alarm & (ev["code"].astype(str) == "910")))
    out["disturb"] = counts(ev["event_type"].isin([EventType.SETPOINT_CHANGE, EventType.POWER_ON, EventType.TRIP_START, EventType.PRETRIP_END]))
    out["defrost_start"] = counts(ev["event_type"] == EventType.DEFROST_START)

    # defrost intervals
    ds = np.sort(ev.loc[ev["event_type"] == EventType.DEFROST_START, "ts"].to_numpy())
    de = np.sort(ev.loc[ev["event_type"] == EventType.DEFROST_END, "ts"].to_numpy())
    defrost = np.zeros(n, bool)
    dend = np.zeros(n, bool)
    for s in ds:
        j = np.searchsorted(de, s)
        e = de[j] if j < len(de) and (de[j] - s) <= np.timedelta64(4, "h") else s
        p0 = idx.searchsorted(pd.Timestamp(s), side="right") - 1
        p1 = idx.searchsorted(pd.Timestamp(e), side="right") - 1
        if p1 < 0:
            continue
        p0, p1 = max(p0, 0), min(p1, n - 1)
        defrost[p0 : p1 + 1] = True
        dend[p1] = True
    out["defrost"] = defrost
    out["defrost_end"] = dend
    out["has_defrost"] = len(ds) > 0
    return out


def build_frame(log: ContainerLog, cfg: FeatureConfig | None = None) -> pd.DataFrame:
    cfg = cfg or FeatureConfig()
    g = to_grid(log, cfg)
    idx = g.index
    n = len(idx)
    sph = _sph(cfg)
    ev = _event_arrays(log, idx, cfg)

    nan = pd.Series(np.nan, index=idx)
    sup = g["supply_temp"] if "supply_temp" in g else nan
    ret = g["return_temp"] if "return_temp" in g else nan

    # ---- setpoint (inferred if the log does not carry it)
    if "setpoint" in g and g["setpoint"].notna().any():
        sp = g["setpoint"]
        sp_inferred = 0.0
    else:
        base = ret if ret.notna().sum() >= sup.notna().sum() else sup
        sp = base.rolling(_w(cfg, 48), min_periods=_w(cfg, 6)).median().bfill().round(0)
        sp_inferred = 1.0
    frozen = sp <= cfg.frozen_below_c
    ctrl = pd.Series(np.where(frozen, ret, sup), index=idx).fillna(pd.Series(np.where(frozen, sup, ret), index=idx))

    # ---- disturbance / masking
    sp_change = (sp.diff().abs() > 0.5).fillna(False).to_numpy()
    disturb = (ev["disturb"] > 0) | sp_change
    disturb[0] = True  # loading / pull-down at the start of the log
    since_dist = _hours_since(disturb, sph, 999.0)
    since_def_end = _hours_since(ev["defrost_end"], sph, 999.0)
    masked = (since_dist < cfg.mask_after_disturbance_h) | ev["defrost"] | (since_def_end < cfg.mask_after_defrost_h)
    clean = ~(ev["defrost"] | (since_def_end < cfg.mask_after_defrost_h))
    valid = (ctrl.notna() & sp.notna()).to_numpy()

    err_ctrl = ctrl - sp
    err_sup = sup - sp
    err_ret = ret - sp
    delta_air = ret - sup

    f = pd.DataFrame(index=idx)
    f["setpoint"] = sp
    f["is_frozen"] = frozen.astype(float)
    f["setpoint_inferred"] = sp_inferred
    f["err_ctrl"] = err_ctrl
    f["err_sup"] = err_sup
    f["err_ret"] = err_ret
    f["delta_air"] = delta_air.where(clean)
    if "ambient_temp" in g:
        f["ambient"] = g["ambient_temp"]
        f["amb_minus_sp"] = g["ambient_temp"] - sp
    if "humidity" in g:
        f["humidity"] = g["humidity"]

    def roll(s: pd.Series, hours: float, fn: str) -> pd.Series:
        w = _w(cfg, hours)
        return getattr(s.rolling(w, min_periods=max(1, w // 2)), fn)()

    ec = err_ctrl.where(clean)
    for h in (3, 6, 12, 24):
        f[f"err_ctrl_mean{h}"] = roll(ec, h, "mean")
    f["err_ctrl_std6"] = roll(ec, 6, "std")
    f["err_ctrl_std24"] = roll(ec, 24, "std")
    f["err_ctrl_max6"] = roll(ec.abs(), 6, "max")
    f["err_ctrl_slope6"] = (roll(ec, 3, "mean") - roll(ec, 3, "mean").shift(_w(cfg, 3))) / 3.0
    f["err_ret_mean6"] = roll(err_ret.where(clean), 6, "mean")
    f["delta_air_mean6"] = roll(delta_air.where(clean), 6, "mean")
    f["delta_air_mean24"] = roll(delta_air.where(clean), 24, "mean")
    f["delta_air_std6"] = roll(delta_air.where(clean), 6, "std")
    f["delta_air_trend"] = f["delta_air_mean6"] - f["delta_air_mean24"]
    if "ambient_temp" in g:
        amb = g["ambient_temp"]
        f["ambient_mean24"] = roll(amb, 24, "mean")
        f["ambient_max24"] = roll(amb, 24, "max")
        f["amb_minus_sp_mean24"] = f["ambient_mean24"] - sp
        hot = (amb > cfg.hot_c).astype(float).where(amb.notna())
        f["hot_hours_24"] = hot.rolling(_w(cfg, 24), min_periods=1).sum() / sph
        f["hot_hours_72"] = hot.rolling(_w(cfg, 72), min_periods=1).sum() / sph

    # ---- unit-free "drift from own baseline" for effort / refrigerant-side signals
    start_valid = _w(cfg, cfg.mask_after_disturbance_h)
    end_valid = start_valid + _w(cfg, cfg.baseline_hours)
    pos = np.arange(n)
    in_base = (pos >= start_valid) & (pos < end_valid) & clean
    for col in ("current_a", "suction_press", "discharge_press", "freq"):
        if col not in g:
            continue
        x = g[col].where(clean)
        base = x.where(in_base).expanding(min_periods=6).median().ffill()
        for h in (6, 24):
            f[f"rel_{col}_{h}"] = roll(x, h, "mean") / base.replace(0, np.nan) - 1.0

    # ---- event-history features
    for name, key in (("alarm", "alarm_any"), ("alarm_sev3", "alarm_sev3"), ("alarm_sensor", "alarm_sensor"),
                      ("alarm_power", "alarm_power"), ("alarm_comp", "alarm_comp"), ("alarm_ctrl", "alarm_ctrl")):
        s = pd.Series(ev[key], index=idx)
        f[f"{name}_24h"] = s.rolling(_w(cfg, 24), min_periods=1).sum()
    f["alarm_72h"] = pd.Series(ev["alarm_any"], index=idx).rolling(_w(cfg, 72), min_periods=1).sum()
    f["hours_since_alarm"] = _hours_since(ev["alarm_any"] > 0, sph, 240.0)
    f["poweroff_72h"] = pd.Series(ev["poweroff"], index=idx).rolling(_w(cfg, 72), min_periods=1).sum()
    f["defrost_24h"] = pd.Series(ev["defrost_start"], index=idx).rolling(_w(cfg, 24), min_periods=1).sum()
    f["hours_since_defrost_end"] = _hours_since(ev["defrost_end"], sph, 48.0) if ev["has_defrost"] else np.nan
    f["hours_since_disturbance"] = np.minimum(since_dist, 240.0)
    f["trip_hours"] = np.arange(n) / sph

    # ---- labels
    tol = np.where(frozen.to_numpy(), cfg.tol_frozen_c, cfg.tol_chilled_c)
    bad = (err_ctrl.abs().to_numpy() > tol) & valid & ~masked
    m = cfg.min_excursion_steps
    exc_state = (pd.Series(bad.astype(float)).rolling(m, min_periods=m).min() == 1.0).fillna(False).to_numpy()
    alarm_ev = ev["alarm"] > 0
    for h in cfg.horizons_h:
        steps = _w(cfg, h)
        f[f"y_exc_{h}"] = _future_any(exc_state, steps)
        f[f"y_alarm_{h}"] = _future_any(alarm_ev, steps)

    f["exc_now"] = exc_state
    f["masked"] = masked
    f["valid"] = valid
    f.insert(0, "brand", log.brand)
    f.insert(0, "container_id", log.container_id)
    return f


def build_frames(logs: list[ContainerLog], cfg: FeatureConfig | None = None) -> tuple[list[pd.DataFrame], list[tuple[str, str]]]:
    cfg = cfg or FeatureConfig()
    frames, errors = [], []
    for lg in logs:
        try:
            frames.append(build_frame(lg, cfg))
        except Exception as exc:  # noqa: BLE001
            errors.append((lg.container_id, f"{type(exc).__name__}: {exc}"))
    return frames, errors


def feature_columns(frame: pd.DataFrame) -> list[str]:
    return [c for c in frame.columns if c not in META_COLS + HELPER_COLS and not c.startswith("y_")]
