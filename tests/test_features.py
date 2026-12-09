import numpy as np
import pandas as pd

from reefer_predict import FeatureConfig, build_frame, read_folder
from reefer_predict.features import feature_columns
from reefer_predict.schema import ContainerLog


def _logs(sim_dir):
    logs, _ = read_folder(sim_dir)
    return logs


def test_features_never_use_the_future(sim_dir):
    cfg = FeatureConfig()
    lg = [x for x in _logs(sim_dir) if len(x.events) > 20][0]
    full = build_frame(lg, cfg)
    cut = lg.readings.index[len(lg.readings) // 2]
    short = ContainerLog(
        lg.container_id, lg.brand, lg.readings[lg.readings.index <= cut],
        lg.events[lg.events["ts"] <= cut], "cut",
    )
    part = build_frame(short, cfg)
    cols = feature_columns(full)
    common = part.index[:-3]  # ignore the last partial bins
    a, b = full.loc[common, cols], part.loc[common, cols]
    pd.testing.assert_frame_equal(a, b, check_exact=False, rtol=1e-9, atol=1e-9)


def test_labels_are_nan_when_the_window_runs_past_the_end(sim_dir):
    cfg = FeatureConfig()
    fr = build_frame(_logs(sim_dir)[0], cfg)
    assert fr["y_exc_24"].iloc[-24:].isna().all()
    assert fr["y_exc_24"].iloc[:-24].notna().all()
    assert set(fr["y_exc_6"].dropna().unique()) <= {0.0, 1.0}


def test_hot_weather_features_present(sim_dir):
    fr = build_frame(_logs(sim_dir)[0], FeatureConfig())
    for c in ("hot_hours_24", "ambient_max24", "amb_minus_sp_mean24"):
        assert c in fr.columns
    assert fr["hot_hours_24"].max() <= 24.0001


def test_brands_share_core_features_and_differ_only_in_optional_sensors(sim_dir):
    cfg = FeatureConfig()
    by = {}
    for lg in _logs(sim_dir):
        by.setdefault(lg.brand, set()).update(feature_columns(build_frame(lg, cfg)))
    core = lambda cols: {c for c in cols if not c.startswith("rel_")}  # rel_* depend on which sensors a layout logs
    assert core(by["carrier"]) == core(by["starcool"])
    # mixed fleets still combine into one table (missing sensors become NaN, which the trees handle)
    frames = [build_frame(lg, cfg) for lg in _logs(sim_dir)[:6]]
    both = pd.concat(frames)
    assert set(feature_columns(both)) == set().union(*[set(feature_columns(f)) for f in frames])


def test_30_minute_logs_are_resampled_to_the_common_grid(sim_dir):
    logs = _logs(sim_dir)
    half_hour = [l for l in logs if abs(l.interval_minutes() - 30) < 1]
    assert half_hour, "simulation should contain some 30-minute StarCool logs"
    fr = build_frame(half_hour[0], FeatureConfig())
    assert (fr.index.to_series().diff().dropna() == pd.Timedelta(minutes=60)).all()
