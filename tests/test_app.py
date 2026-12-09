"""The web interface (app.py): text parity, safe uploads, and the full flow in both languages.

Skipped when gradio is not installed (``pip install -e ".[web]"``).
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

import pytest

pytest.importorskip("gradio")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app  # noqa: E402
from reefer_predict.i18n import set_language  # noqa: E402


@pytest.fixture(autouse=True)
def _restore_language():
    yield
    set_language("es")


def _no_progress(*_a, **_k):
    return None


def test_both_languages_have_the_same_texts_and_placeholders():
    es, en = app.TEXT["es"], app.TEXT["en"]
    assert set(es) == set(en)
    ph = lambda s: sorted(re.findall(r"\{(\w+)\}", s))  # noqa: E731
    # the help text is not .format()-ed (it contains JSON braces), everything else is
    assert [k for k in es if k != "help" and ph(es[k]) != ph(en[k])] == []


def test_zip_extraction_cannot_escape_or_smuggle_files(tmp_path):
    z = tmp_path / "mix.zip"
    with zipfile.ZipFile(z, "w") as zf:
        zf.writestr("../../evil.csv", "a,b\n1,2\n")           # path traversal
        zf.writestr("/abs/evil2.csv", "a,b\n1,2\n")           # absolute path
        zf.writestr("folder/ok.csv", "a,b\n1,2\n")
        zf.writestr("run.exe", "MZ")                           # not a log
        zf.writestr("__MACOSX/._ok.csv", "junk")
        zf.writestr("notes.txt", "hello")
    dest = tmp_path / "work"
    kept, ignored = app.collect_files([str(z)], dest)
    assert (kept, ignored) == (4, 2)
    inside = {p.resolve() for p in dest.rglob("*") if p.is_file()}
    assert len(inside) == 4
    assert all(dest.resolve() in p.parents for p in inside)
    # nothing was written outside the destination folder
    assert not (tmp_path / "evil.csv").exists() and not (tmp_path.parent / "evil.csv").exists()
    assert not Path("/abs/evil2.csv").exists()


def test_bad_inputs_get_clear_errors(tmp_path):
    bad = tmp_path / "broken.zip"
    bad.write_bytes(b"not a zip")
    with pytest.raises(app.InputError) as e:
        app.collect_files([str(bad)], tmp_path / "w1")
    assert e.value.key == "err_zip"
    with pytest.raises(app.InputError) as e:
        app.collect_files([str(tmp_path / f"{i}.csv") for i in range(app.MAX_FILES + 1)], tmp_path / "w2")
    assert e.value.key == "err_too_many_files"

    res = app.run_files("en", [], [], "auto", "auto", 2, 3, "", None, progress=_no_progress)
    assert res["error"]["key"] == "err_no_files"
    f = tmp_path / "a.csv"
    f.write_text("x\n")
    res = app.run_files("es", [str(f)], [], "auto", "auto", 2, 3, "{not json", None, progress=_no_progress)
    assert res["error"]["key"] == "err_map"
    res = app.run_files("es", [str(f)], [], "auto", "auto", 99, 3, "", None, progress=_no_progress)
    assert res["error"]["key"] == "err_tol"
    res = app.run_files("es", [str(f)], [], "auto", "auto", 2, 3, "", None, progress=_no_progress)
    assert res["error"]["key"] == "err_too_few"
    # the visitor sees a readable message, in their language, not a traceback
    assert "al menos" in app.status_text("es", res) and "at least" in app.status_text("en", res)


def test_full_flow_renders_in_spanish_and_english_without_recomputing(sim_dir):
    files = sorted(str(p) for p in Path(sim_dir).rglob("*.csv"))
    assert len(files) >= app.MIN_CONTAINERS
    st = app.run_files("es", files, [], "auto", "auto", 2, 3, "", None, progress=_no_progress)
    assert "error" not in st, st
    assert st["n_trained"] == len(files) and st["scored_on"] == "train"

    es = app.render("es", st)
    assert len(es) == 11
    status_es, results_es = es[0], es[1]
    assert "contenedores evaluados" in status_es and results_es["visible"] is True
    table_es, eval_es = es[5], es[3]
    assert "Nivel" in table_es.columns and set(table_es["Nivel"]) <= {"BAJO", "MEDIO", "ALTO", "SIN DATOS"}
    assert "Objetivo" in eval_es.columns and eval_es["Objetivo"].str.contains("excursión|alarma").all()
    assert es[4]["value"].size[0] > 300 and es[7]["value"].size[0] > 300  # both charts are real images

    en = app.render("en", st)
    assert "containers scored" in en[0]
    assert "Level" in en[5].columns and set(en[5]["Level"]) <= {"LOW", "MEDIUM", "HIGH", "NO DATA"}
    assert "Target" in en[3].columns
    # downloads exist and follow the language
    assert Path(es[8]["value"]).name == "informe_de_riesgo.csv" and Path(en[8]["value"]).name == "risk_report.csv"
    assert Path(en[10]["value"]).exists()
    # reasons are translated from the same scoring pass
    assert (es[5]["Motivos"] != en[5]["Reasons"]).any()

    # keeping the selected container across a language change
    cid = es[6]["choices"][-1][1]
    again = app.render("en", st, cid)
    assert again[6]["value"] == cid


def test_two_visitors_in_different_languages_do_not_mix(sim_dir):
    from concurrent.futures import ThreadPoolExecutor

    files = sorted(str(p) for p in Path(sim_dir).rglob("*.csv"))[:3]

    def visit(lang):
        res = app.run_files(lang, files, [], "auto", "auto", 2, 3, "", None, progress=_no_progress)
        return app.status_text(lang, res)

    with ThreadPoolExecutor(2) as ex:
        a, b = ex.map(visit, ["es", "en"])
    assert "al menos" in a and "at least" in b


def test_web_presentation_has_both_languages_and_its_images():
    """The header texts and every chart explanation exist in Spanish and English, and each chart file is in docs/."""
    import web_gallery
    import web_ui

    assert set(web_ui.H["es"]) == set(web_ui.H["en"])
    for g in web_gallery.GALERIA:
        assert set(g["es"]) == set(g["en"]) == {"title", "what", "read", "example"}
        assert (Path(__file__).resolve().parent.parent / "docs" / "ejemplos" / g["file"]).is_file()
    for lang in ("es", "en"):
        assert "REEFER" in web_ui.hero_html(lang)
        assert web_ui.gallery_html(lang).count('class="rf-card"') == len(web_gallery.GALERIA)
