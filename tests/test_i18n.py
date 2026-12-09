import re

import matplotlib
import pandas as pd
import pytest

matplotlib.use("Agg")

from reefer_predict import i18n, load_logs, read_folder
from reefer_predict.cli import main
from reefer_predict.plots import container_timeline_chart, fleet_risk_chart


@pytest.fixture(autouse=True)
def restore_language():
    before = i18n.get_language()
    yield
    i18n.set_language(before)


def test_spanish_is_the_default():
    assert i18n.get_language() == "es"


def test_every_message_exists_in_both_languages_with_same_placeholders():
    ph = lambda s: sorted(re.findall(r"\{(\w+)(?:[!:][^}]*)?\}", s))
    for key, (es, en) in i18n._M.items():
        assert es.strip() and en.strip(), key
        assert ph(es) == ph(en), f"placeholders differ for {key}"


def test_language_switch_changes_messages():
    assert i18n.t("lvl.HIGH") == "ALTO"
    i18n.set_language("en")
    assert i18n.t("lvl.HIGH") == "HIGH"
    with pytest.raises(ValueError):
        i18n.set_language("fr")


def test_reader_messages_are_spanish(tmp_path):
    f = tmp_path / "x.csv"
    f.write_text("no es un registro\n1,2,3\n")
    with pytest.raises(Exception, match="fila de encabezado"):
        from reefer_predict import read_log

        read_log(f)
    g = tmp_path / "y.csv"
    g.write_text("Date,Time,SetPt,SRS,RRS\n03/04/2026,00:00,2,500,4\n")
    lg = __import__("reefer_predict").read_log(g, brand="carrier")
    assert any("unidad de temperatura" in w for w in lg.meta["warnings"])


def test_report_and_summary_are_localized(sim_dir):
    from reefer_predict import train

    logs, _ = load_logs(sim_dir)
    model, _ = train(logs, n_splits=3)
    summary, tls = model.score_logs(logs)
    es = i18n.localize_summary(summary)
    assert {"contenedor", "nivel", "riesgo_exc_12h", "motivos"} <= set(es.columns)
    assert set(es["nivel"]) <= {"BAJO", "MEDIO", "ALTO", "SIN DATOS"}
    rep = i18n.localize_report(model.report_table())
    assert "auc_roc" in rep.columns and rep["objetivo"].str.contains("excursión|alarma").all()
    # explanations are written in Spanish
    text = " ".join(summary["reasons"])
    assert "temperatura" in text or "alarmas" in text or "sin señales" in text
    # charts carry Spanish text
    fig = fleet_risk_chart(summary, "risk_exc_12", 8)
    assert "Probabilidad de excursión" in fig.axes[0].get_title(loc="left")
    cid = next(iter(tls))
    fig2 = container_timeline_chart(tls[cid])
    assert "consigna" in fig2.axes[0].get_title(loc="left")
    assert fig2.axes[0].get_ylabel().startswith("°C respecto")
    # English still available
    i18n.set_language("en")
    assert i18n.localize_summary(summary)["level"].isin(["LOW", "MEDIUM", "HIGH", "NO DATA"]).all()
    assert "Chance of a temperature excursion" in fleet_risk_chart(summary, "risk_exc_12", 8).axes[0].get_title(loc="left")


def test_cli_speaks_spanish_by_default_and_english_on_request(tmp_path, capsys):
    d = tmp_path / "logs"
    assert main(["simulate", "--out", str(d), "--n", "6", "--seed", "2"]) == 0
    assert "Se escribieron 6 viajes simulados" in capsys.readouterr().out
    assert main(["inspect", str(d)]) == 0
    out = capsys.readouterr().out
    assert "columnas:" in out and "eventos" in out
    assert main(["--lang", "en", "inspect", str(d)]) == 0
    assert "columns:" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        main(["--help"])
    help_text = capsys.readouterr().out
    assert "Lee los registros" in help_text and "uso:" in help_text
    i18n.set_language("es")
