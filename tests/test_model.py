import numpy as np
import pandas as pd
import pytest

from reefer_predict import ReeferRiskModel, load_logs, train
from reefer_predict.cli import main


@pytest.fixture(scope="module")
def trained(sim_dir):
    logs, errors = load_logs(sim_dir)
    assert errors == []
    model, ferr = train(logs, n_splits=4)
    return model, logs


def test_training_produces_evaluated_models(trained):
    model, _ = trained
    rep = model.report_table().set_index("target")
    assert "exc_6" in rep.index
    # evaluation is out-of-container, so beating coin-flip here is meaningful
    assert rep.loc["exc_6", "roc_auc"] > 0.7


def test_scoring_one_row_per_container_with_levels(trained):
    model, logs = trained
    summary, timelines = model.score_logs(logs)
    assert len(summary) == len(logs)
    assert set(summary["level"]) <= {"LOW", "MEDIUM", "HIGH", "NO DATA"}
    assert (summary.loc[summary["in_excursion_now"], "level"] == "HIGH").all()
    assert set(timelines) == {l.container_id for l in logs}


def test_save_load_roundtrip(trained, tmp_path):
    model, logs = trained
    f = tmp_path / "m.joblib"
    model.save(f)
    again = ReeferRiskModel.load(f)
    s1, _ = model.score_logs(logs[:4])
    s2, _ = again.score_logs(logs[:4])
    pd.testing.assert_frame_equal(s1.drop(columns=["reasons"]), s2.drop(columns=["reasons"]))


def test_too_few_containers_is_a_clear_error(sim_dir):
    logs, _ = load_logs(sim_dir)
    with pytest.raises(ValueError, match="al menos 6|at least 6"):
        train(logs[:3])


def test_cli_end_to_end(tmp_path, capsys):
    d = tmp_path / "logs"
    assert main(["simulate", "--out", str(d), "--n", "24", "--seed", "5"]) == 0
    assert main(["inspect", str(d)]) == 0
    m = tmp_path / "model.joblib"
    assert main(["train", "--logs", str(d), "--out", str(m)]) == 0
    out = tmp_path / "risk.csv"
    assert main(["score", "--logs", str(d), "--model", str(m), "--out", str(out), "--timelines", str(tmp_path / "tl")]) == 0
    rep = pd.read_csv(out)
    assert len(rep) == 24 and "nivel" in rep and set(rep["nivel"]) <= {"BAJO", "MEDIO", "ALTO", "SIN DATOS"}
    assert len(list((tmp_path / "tl").glob("*.csv"))) == 24
