"""Two charts for reading the results: fleet ranking and one container's timeline.

Chart text follows the interface language (Spanish by default, see i18n).
Colour follows the dataviz palette (blue / orange / aqua, checked for colour-blind
separation); because orange and aqua are pale on white, every line is also named
directly on the chart. Each chart is paired with a table in the demo notebook.
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import matplotlib.dates as mdates
from matplotlib.patches import Patch

from .i18n import format_day, level_label, t

SURFACE, TEXT, TEXT2, GRID = "#ffffff", "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE, AQUA, GRAY = "#257de0", "#f47230", "#00b894", "#9c9c9c"


def _style(ax):
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=TEXT2, labelsize=9, length=0)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


_LEVEL_RANK = {"HIGH": 0, "MEDIUM": 1, "LOW": 2, "NO DATA": 3}


def fleet_risk_chart(summary: pd.DataFrame, col: str = "risk_exc_12", top: int = 15):
    """Ranked horizontal bars: which containers need attention, and why.

    Two bars per container: chance of a temperature excursion (blue) and of an equipment
    alarm (aqua) over the same horizon. A gray excursion bar means it is already out of
    range (nothing left to predict). Containers are ranked by level first, so the level
    printed on the right always has a visible reason (or a note that points to the table).
    """
    alarm_col = col.replace("exc", "alarm")
    d = summary.copy()
    d["_rank"] = d["level"].map(_LEVEL_RANK).fillna(9)
    d["_worst"] = d[[c for c in (col, alarm_col) if c in d]].max(axis=1).fillna(0)
    d = d[d["_rank"] < 3].sort_values(["_rank", "_worst"], ascending=[True, False]).head(top)[::-1].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(10.5, 0.55 * len(d) + 2.2), facecolor=SURFACE)
    _style(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    y = np.arange(len(d))
    h = 0.34
    inx = d["in_excursion_now"].to_numpy(bool)
    # already out of range: it is happening, so the bar is full and gray (the model has nothing left to predict)
    exc_vals = np.where(inx, 1.0, d[col].fillna(0).to_numpy())
    ax.barh(y + h / 2, exc_vals, height=h * 0.92, color=[GRAY if x else BLUE for x in inx])
    has_alarm = alarm_col in d
    if has_alarm:
        ax.barh(y - h / 2, d[alarm_col].fillna(0), height=h * 0.92, color=AQUA)
    for yy, lvl, out, why in zip(y, d["level"], inx, d["reasons"] if "reasons" in d else [""] * len(d)):
        if out:
            label = t("ch.out_of_range")
        else:
            first = str(why).split(";")[0].split(" (")[0].strip()   # main phrase, without the "(habitual ...)" detail
            first = first if len(first) <= 46 else first[:45].rstrip() + "…"
            label = level_label(lvl) + (f"\n{first}" if first else "")
        ax.text(1.02, yy, label, va="center", fontsize=8.5, color=TEXT, linespacing=1.25)
    ax.set_yticks(y)
    ax.set_yticklabels(d["container_id"])
    ax.set_ylim(-0.7, len(d) - 0.3)
    ax.set_xlim(0, 1.0)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    horizon = col.rsplit("_", 1)[-1]
    ax.set_title(t("ch.fleet_title", h=horizon, n=len(d)), loc="left", color=TEXT, fontsize=11)
    handles = [Patch(color=BLUE, label=t("ch.bar_exc"))]
    if has_alarm:
        handles.append(Patch(color=AQUA, label=t("ch.bar_alarm")))
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0, -0.07), frameon=False, fontsize=8.5,
              labelcolor=TEXT, ncols=2, borderaxespad=0)
    fig.text(0.01, 0.01, t("ch.fleet_note"), fontsize=7.5, color=TEXT2, ha="left", va="bottom")
    fig.tight_layout(rect=(0, 0.035, 0.97, 1))
    return fig


def container_timeline_chart(tl: pd.DataFrame, tol_c: float = 2.0, watch: float = 0.10, alert: float = 0.40, title: str = ""):
    """Temperature error, ambient and model risk for one container, on a shared time axis.

    Three separate panels (never a dual axis): different units get different axes.
    Gaps in the temperature line are defrost cycles and the pull-down after loading, which
    are excluded from the excursion definition and from risk scoring.
    """
    has_amb = "ambient" in tl and tl["ambient"].notna().any()
    n = 3 if has_amb else 2
    fig, axes = plt.subplots(n, 1, figsize=(9, 2.6 * n + 0.3), sharex=True, facecolor=SURFACE,
                             gridspec_kw={"height_ratios": [1.2] + [0.8] * (n - 2) + [1.2]})
    x = tl.index

    ax = axes[0]
    _style(ax)
    err = tl["err_ctrl"].where(~tl["masked"])
    lo = min(-6.0, float(err.min()) - 1.0) if err.notna().any() else -6.0
    hi = max(6.0, float(err.max()) + 1.0) if err.notna().any() else 6.0
    ax.axhspan(-tol_c, tol_c, color="#f0f0f0", zorder=0)
    ax.axhline(0, color=GRAY, linewidth=0.8)
    ax.plot(x, err, color=BLUE, linewidth=2)
    # keep the excursion band continuous across defrost gaps
    outside = (err.abs() > tol_c).where(err.notna())
    exc = outside.ffill().fillna(False).to_numpy(bool)
    ax.fill_between(x, lo, hi, where=exc, color=GRAY, alpha=0.25, linewidth=0)
    ax.set_ylim(lo, hi)
    ax.set_ylabel(t("ch.c_from_sp"), color=TEXT2, fontsize=9)
    ax.text(1.01, tol_c, t("ch.allowed", tol=tol_c), color=TEXT2, fontsize=8, va="center", ha="left",
            transform=ax.get_yaxis_transform(), clip_on=False)
    if exc.any():
        ax.text(x[exc][0], hi - 0.3, t("ch.excursion"), color=TEXT, fontsize=8.5, va="top")
    ax.set_title(title or t("ch.tl_title", cid=tl["container_id"].iloc[0], sp=tl["setpoint"].iloc[-1]), loc="left", color=TEXT, fontsize=11)

    i = 1
    if has_amb:
        ax = axes[1]
        _style(ax)
        ax.plot(x, tl["ambient"], color=BLUE, linewidth=2)
        ax.axhline(30, color=GRAY, linewidth=0.8, linestyle=(0, (4, 3)))
        ax.text(1.01, 30, t("ch.heat_line"), color=TEXT2, fontsize=8, va="center", ha="left",
                transform=ax.get_yaxis_transform(), clip_on=False)
        ax.set_ylabel(t("ch.ambient"), color=TEXT2, fontsize=9)
        i = 2

    ax = axes[i]
    _style(ax)
    alarming = tl["alarm_24h"].to_numpy() > 0
    ax.fill_between(x, 0, 1.02, where=alarming, color=GRAY, alpha=0.18, linewidth=0)
    series = [("risk_exc_6", BLUE, t("ch.s_exc6")), ("risk_exc_24", ORANGE, t("ch.s_exc24")),
              ("risk_alarm_12", AQUA, t("ch.s_alarm12"))]
    for col, color, label in series:
        if col in tl and tl[col].notna().any():
            ax.plot(x, tl[col], color=color, linewidth=2, label=label)
    for y, name in ((watch, t("ch.watch")), (alert, t("ch.alert"))):
        ax.axhline(y, color=GRAY, linewidth=0.8, linestyle=(0, (4, 3)))
        ax.text(1.01, y, f"{name}\n{y:.0%}", color=TEXT2, fontsize=8, va="center", ha="left",
                transform=ax.get_yaxis_transform(), clip_on=False)
    ax.set_ylim(0, 1.02)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.set_ylabel(t("ch.risk"), color=TEXT2, fontsize=9)
    handles, labels = ax.get_legend_handles_labels()
    if alarming.any():
        handles.append(Patch(color=GRAY, alpha=0.35))
        labels.append(t("ch.alarms_active"))
    ax.legend(handles, labels, loc="lower left", bbox_to_anchor=(0, 1.0), frameon=False, fontsize=8.5,
              labelcolor=TEXT, ncols=2, borderaxespad=0.2)
    ax.xaxis.set_major_formatter(lambda v, _: format_day(mdates.num2date(v)))
    fig.tight_layout()
    return fig
