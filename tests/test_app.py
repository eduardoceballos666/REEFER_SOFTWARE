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
    """The gallery texts and every chart explanation exist in Spanish and English, and each chart file is in docs/."""
    import web_gallery
    import web_ui

    assert set(web_ui.H["es"]) == set(web_ui.H["en"])
    for g in web_gallery.GALERIA:
        assert set(g["es"]) == set(g["en"]) == {"title", "what", "read", "example"}
        assert (Path(__file__).resolve().parent.parent / "docs" / "ejemplos" / g["file"]).is_file()
    for lang in ("es", "en"):
        html = web_ui.gallery_html(lang)
        assert html.count('class="rf-card"') == len(web_gallery.GALERIA)
        assert "<a " not in html  # the gallery does not link to any file


def test_home_page_is_bilingual_and_named_reefer_predictor():
    """The home page has the same content in both languages, uses the product name, shows real rows and links to nothing."""
    import web_home

    root = Path(__file__).resolve().parent.parent
    es, en = web_home.HOME["es"], web_home.HOME["en"]
    assert set(es) == set(en)
    for key in es:
        assert type(es[key]) is type(en[key]), key
        if isinstance(es[key], (list, tuple)):
            assert len(es[key]) == len(en[key]), key
    for lang in ("es", "en"):
        hero, page = web_home.hero_html(lang), web_home.home_html(lang)
        assert "Reefer Predictor" in hero and "Reefer Predictor" in web_home.brandbar_html(lang)
        assert hero.count('class="rp-tile ') == 4 and web_home.FOTOS["carrier"] in hero and web_home.FOTOS["starcool"] in hero
        assert page.count('<section class="rp-sec') == 10
        assert page.count("<li><span class=\"rp-n\">") == len(web_home.HOME[lang]["how_steps"]) + len(web_home.HOME[lang]["ex_steps"])
        assert page.count("<figure><img") == len(web_home.HOME[lang]["ex_figs"]) == 2
        for g in web_home.HOME[lang]["ex_figs"]:
            assert (root / "docs" / "img" / g[0]).is_file()
        assert page.count('class="rp-mc"') == len(web_home.HOME[lang]["ml_used"])
        assert page.count('class="rp-mc rp-opt"') == len(web_home.HOME[lang]["ml_opt"])
        assert page.count('class="rp-viz"') == len(web_home.HOME[lang]["viz"])
        for g in web_home.HOME[lang]["viz"]:
            assert (root / "docs" / "ejemplos" / g[0]).is_file()
        # the only links on the page go to the vendor pages of the download devices, and open in a new tab
        devs = web_home.HOME[lang]["ex_devs"]
        assert "<a " not in hero and page.count("<a ") == len(devs) == 2
        assert [d[4] for d in devs] == ["https://am-solution.com/innovative-parts/ura/", "https://am-solution.com/innovative-parts/uha-ml3/"]
        for d in devs:
            assert f'<a href="{d[4]}" target="_blank" rel="noopener noreferrer">' in page
        assert "URA" in page and "UHA ML3" in page and "github.com" not in hero + page and "colab" not in (hero + page).lower()
    # rules inside @media are left unprefixed (Gradio adds its own prefix there); top-level rules are scoped
    css = web_home.HOME_CSS
    assert ".gradio-container .rp-top {" in css
    assert "  .rp-top {grid-template-columns" in css


def test_app_builds_with_home_tab_first_and_without_github_links():
    """The web app builds, its first tab is the home page, and no component links to GitHub or Colab."""
    import app

    cfg = app.demo.get_config_file()
    labels = [c["props"].get("label") for c in cfg["components"] if c["type"] == "tabitem"]
    assert labels[:4] == ["🏠 Inicio", "📊 Ejemplos del cuaderno", "🧪 Demo con datos simulados", "📂 Mis registros"]
    text = " ".join(str(c["props"].get("value", "")) for c in cfg["components"])
    assert "github.com" not in text and "colab.research" not in text
    import web_ui

    for lang in ("es", "en"):
        foot = web_ui.footer_html(lang)
        assert "github.com" not in foot and "<a " not in foot
        assert "0999753633" in foot and "eduardoceballos@yahoo.com" in foot and "Ing. Eduardo Ceballos" in foot
    assert "Desarrollador del software:" in web_ui.footer_html("es")


def test_presentation_only_mode_has_no_tabs_or_tools():
    """With show_tools=False the app is just the home page: no tabs, no uploads, no demo, only the language switch."""
    import app

    def config(show):
        try:
            return app.build_app(show_tools=show).get_config_file()
        finally:
            app.build_app()  # rebuild so the shared language registry belongs to the module-level app again

    hidden = config(False)
    types = {c["type"] for c in hidden["components"]}
    assert not types & {"tabs", "tabitem", "file", "button", "slider", "dataframe", "downloadbutton"}
    assert any("rp-top" in str(c["props"].get("value", "")) for c in hidden["components"])
    assert len(hidden["dependencies"]) == 1  # only the Español / English switch
    shown = config(True)
    labels = [c["props"].get("label") for c in shown["components"] if c["type"] == "tabitem"]
    assert labels[:4] == ["🏠 Inicio", "📊 Ejemplos del cuaderno", "🧪 Demo con datos simulados", "📂 Mis registros"]
    assert len(shown["dependencies"]) > 1
    # on a Hugging Face Space (SPACE_ID set) the tools default to hidden; anywhere else they are shown
    assert app.SHOW_TOOLS is True
