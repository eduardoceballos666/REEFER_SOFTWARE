"""Reefer Predictor - web interface (Gradio), Spanish / English.

Run locally:   pip install -e ".[web]"  &&  python app.py
Hugging Face:  this file is the Space's ``app.py`` (see ``scripts/build_space.sh``).

Two ways in: a demo on simulated trips, or the visitor's own container logs (CSV/TXT/LOG, or a ZIP).
Everything shown to the visitor goes through ``TEXT``; changing the language re-renders the page
from the stored results, so nothing is calculated twice.
"""
from __future__ import annotations

import io
import json
import os
import shutil
import sys
import tempfile
import threading
import time
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _cand in (HERE / "src", HERE.parent / "src", HERE):
    if _cand.is_dir() and str(_cand) not in sys.path and (_cand == HERE or (_cand / "reefer_predict").is_dir()):
        sys.path.insert(0, str(_cand))

import gradio as gr  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from PIL import Image  # noqa: E402

from reefer_predict import FeatureConfig, load_logs  # noqa: E402
from reefer_predict.i18n import level_label, set_language, target_label  # noqa: E402
from reefer_predict.pipeline import train  # noqa: E402
from reefer_predict.plots import container_timeline_chart, fleet_risk_chart  # noqa: E402
from reefer_predict.simulate import simulate_dataset  # noqa: E402
from web_home import FONTS_HEAD, HOME_CSS, brandbar_html, hero_html, home_html  # noqa: E402
from web_ui import CSS, H, gallery_html  # noqa: E402

# Limits that keep a small shared server healthy (the command line has none of them).
MAX_FILES = 300
MAX_CONTAINERS = 250
MAX_ROWS = 2_500_000
MAX_ZIP_MEMBERS = 500
MAX_ZIP_BYTES = 200 * 1024 * 1024
MIN_CONTAINERS = 6
ALLOWED_EXT = {".csv", ".txt", ".tsv", ".log"}
WORK_ROOT = Path(tempfile.gettempdir()) / "reefer_web"
KEEP_SECONDS = 3600
PLOT_LOCK = threading.Lock()  # pyplot keeps global state: draw one figure at a time
# On your own computer the app has four tabs (home, notebook examples, demo, "my logs"). On a Hugging Face Space (which
# sets SPACE_ID) it is only the presentation page, with no tabs and nothing to run; REEFER_SHOW_TOOLS=1 or 0 overrides this.
SHOW_TOOLS = os.environ.get("REEFER_SHOW_TOOLS", "0" if os.environ.get("SPACE_ID") else "1") == "1"

# --------------------------------------------------------------------------------------- texts
TEXT: dict[str, dict[str, str]] = {
    "es": {
        "title": "# Reefer Predictor\n### Anticipa fallas y temperaturas fuera de rango en contenedores refrigerados (Carrier · StarCool)",
        "notice": (
            "Herramienta de apoyo para priorizar inspecciones. **Fue probada solo con datos simulados**: con tus registros "
            "reales, mira primero la tabla de evaluación. Los archivos que subes se procesan en el servidor y se borran en "
            "aproximadamente una hora; si tus registros son confidenciales, usa la versión local (ver *Ayuda*)."
        ),
        "tab_home": "🏠 Inicio",
        "tab_examples": "📊 Ejemplos del cuaderno",
        "tab_demo": "🧪 Demo con datos simulados",
        "tab_logs": "📂 Mis registros",
        "demo_intro": (
            "Simula viajes de contenedores Carrier y StarCool con clima de Guayaquil (calor y más fallas), entrena el "
            "modelo y muestra los resultados. Tarda un par de minutos."
        ),
        "n_label": "Cantidad de viajes simulados",
        "n_info": "Más viajes dan más fallas de ejemplo, pero tardan más",
        "seed_label": "Semilla aleatoria",
        "clim_label": "Clima de la simulación",
        "clim_gye": "Guayaquil (calor, más fallas)",
        "clim_temp": "Templado",
        "demo_btn": "Simular, entrenar y evaluar",
        "logs_intro": (
            "Sube los registros exportados de tus contenedores (**CSV, TXT, TSV o LOG**, o un **ZIP** con varios). Hacen "
            f"falta **al menos {MIN_CONTAINERS} contenedores** para entrenar. El modelo aprende de esos registros y evalúa "
            "cada contenedor en su última lectura."
        ),
        "files_label": "Registros de contenedores",
        "adv_label": "Opciones avanzadas",
        "brand_label": "Marca",
        "brand_auto": "Detectar automáticamente",
        "brand_generic": "Genérico",
        "unit_label": "Unidad de temperatura",
        "unit_auto": "Según el archivo",
        "tolch_label": "Tolerancia carga refrigerada (± °C)",
        "tolfr_label": "Tolerancia carga congelada (± °C)",
        "map_label": "Correspondencia de columnas (JSON, opcional)",
        "map_info": 'Ejemplo: {"supply_temp": "Tsup1", "setpoint": "SP"}',
        "hdr_label": "Fila del encabezado (opcional)",
        "hdr_info": "Número de línea, empezando en 0",
        "new_label": "Evaluar viajes nuevos (opcional)",
        "new_intro": (
            "Si subes archivos aquí, el modelo se entrena con los de arriba (historial) y se evalúan estos viajes nuevos. "
            "Si no, se evalúan los mismos registros usados para entrenar."
        ),
        "new_files_label": "Registros de viajes nuevos",
        "analyze_btn": "Entrenar y evaluar",
        "h_eval": "### Qué tan bien funciona el modelo",
        "eval_note": (
            "Se calcula con validación por contenedor: ningún contenedor sirve a la vez para entrenar y para probar. "
            "*Frecuencia* es la fracción del tiempo en que ocurre el evento; si es baja, mira la **precisión media**. "
            "*Nivel ALTO* indica, si actúas al pasar el 40 % de riesgo, cuántos avisos son correctos y cuántos eventos "
            "reales se captan."
        ),
        "eval_note_demo": "**Son datos simulados:** sirven para ver cómo funciona el programa, no demuestran precisión con tus contenedores.",
        "h_fleet": "### Contenedores con más riesgo",
        "fleet_label": "Ranking de riesgo",
        "h_table": "### Tabla de la flota",
        "h_detail": "### Detalle de un contenedor",
        "container_label": "Contenedor",
        "tl_label": "Línea de tiempo del contenedor",
        "dl_report": "Descargar informe (CSV)",
        "dl_eval": "Descargar evaluación (CSV)",
        "dl_model": "Descargar modelo (.joblib)",
        "help_label": "Ayuda: cómo obtener los registros y leer los resultados",
        "col_container": "Contenedor",
        "col_brand": "Marca",
        "col_level": "Nivel",
        "col_exc12": "Excursión 12 h (%)",
        "col_alarm12": "Alarma 12 h (%)",
        "col_anomaly": "Anomalía (0-1)",
        "col_out": "Fuera de rango",
        "col_reasons": "Motivos",
        "yes": "sí",
        "no": "no",
        "ev_target": "Objetivo",
        "ev_pos": "Casos positivos",
        "ev_prev": "Frecuencia (%)",
        "ev_auc": "AUC",
        "ev_ap": "Precisión media",
        "ev_prec": "Precisión nivel ALTO",
        "ev_rec": "Sensibilidad nivel ALTO",
        "ev_ep": "Episodios avisados antes",
        "ev_lead": "Anticipación mediana (h)",
        "st_ok": "**{n} contenedores evaluados** (modelo entrenado con {nt}). Nivel **ALTO: {h}** · **MEDIO: {m}** · BAJO: {l}",
        "st_nodata": " · SIN DATOS: {k}",
        "st_in_sample": (
            "Se evaluaron los mismos registros usados para entrenar. Para vigilar viajes futuros, entrena con el historial "
            "y sube los viajes nuevos en «Evaluar viajes nuevos»."
        ),
        "st_skipped": "No se pudieron leer {k} archivo(s):",
        "st_ignored": "Se ignoraron {k} archivo(s) que no son CSV, TXT, TSV ni LOG.",
        "err_no_files": "Sube al menos un archivo.",
        "err_too_few": (
            f"Se leyeron **{{n}}** contenedores; se necesitan al menos **{MIN_CONTAINERS}** para entrenar. Revisa que los "
            "archivos tengan fecha, consigna y temperatura de aire (ver *Ayuda*)."
        ),
        "err_too_many_files": f"Demasiados archivos (máximo {MAX_FILES}). Usa la línea de comandos o el cuaderno para flotas grandes.",
        "err_too_big": f"Demasiados datos para este servidor (máximo {MAX_CONTAINERS} contenedores y {MAX_ROWS:,} filas). Usa la línea de comandos o el cuaderno.",
        "err_map": "El JSON de correspondencia de columnas no es válido: {d}",
        "err_tol": "Las tolerancias deben estar entre 0,5 y 10 °C.",
        "err_zip": "No se pudo abrir el ZIP «{d}».",
        "err_unexpected": "Ocurrió un error al procesar los datos: {d}",
        "p_sim": "Simulando viajes…",
        "p_read": "Leyendo registros…",
        "p_train": "Entrenando el modelo (es la parte lenta)…",
        "p_score": "Evaluando contenedores…",
        "footer": "Reefer Predictor · Interfaz en español e inglés",
        "help": """
**Cómo sacar los registros de cada equipo**

- **Carrier (DataCORDER):** con DataLINE / DataVIEW abre el archivo del DataCORDER, genera el informe de datos crudos
  (*Raw Data Report*) y guárdalo con *Save Report As* en texto o CSV. Los archivos **`.dcx`** son binarios propietarios
  y no se pueden leer: hay que exportarlos.
- **StarCool (StarView):** conéctate a la unidad, usa *Retrieve from unit* y guarda el registro como **CSV**.
- Los nombres de los menús pueden cambiar según la versión del programa. Sirve cualquier CSV o texto con una fila de
  encabezados que incluya fecha y hora, consigna y temperatura de aire (suministro o retorno).
- El identificador del contenedor (por ejemplo `CMAU0296290`) se toma del encabezado del archivo o de su nombre.

**Si no reconoce tus columnas**, abre *Opciones avanzadas* e indica la correspondencia en JSON (nombre canónico → texto
exacto de tu encabezado), por ejemplo `{"supply_temp": "Tsup1", "return_temp": "Tret", "setpoint": "SP"}`. Nombres
canónicos: `setpoint`, `supply_temp`, `return_temp`, `ambient_temp`, `humidity`, `current_a`, `evap_temp`,
`suction_press`, `discharge_press`, `freq` (y otros en el README).

**Cómo leer los resultados**

- **Nivel ALTO:** alguna probabilidad ≥ 40 %, o ya está fuera de rango, o hubo una alarma crítica en las últimas 24 h.
  **MEDIO:** alguna probabilidad ≥ 10 %, o cualquier alarma en 24 h, o anomalía extrema. **BAJO:** nada de lo anterior.
- Las probabilidades están calibradas con la frecuencia de fallas de la flota que se usó para entrenar. Las excursiones
  son raras, así que un 10 % ya es varias veces lo normal.
- Una barra gris llena en el ranking significa que el contenedor **ya está fuera de rango**: no hay nada que predecir,
  hay que actuar.
- *Anomalía* mide qué tan raro es el comportamiento actual comparado con la flota; no es una probabilidad de falla.

**Límites y privacidad**

- Probado solo con datos simulados; el catálogo de alarmas StarCool está sin verificar contra el manual oficial.
- Este servidor es compartido y pequeño: máximo """
        f"{MAX_CONTAINERS} contenedores y {MAX_FILES} archivos por análisis. Tus archivos se borran en cerca de una hora y el "
        """modelo no se guarda en el servidor.
- Si tus registros son confidenciales, ejecuta la herramienta en tu propia computadora.
- El archivo `.joblib` descargable sirve para usarlo con la línea de comandos en tu propia computadora. Nunca abras
  archivos `.joblib` de terceros: pueden ejecutar código.
""",
    },
    "en": {
        "title": "# Reefer Predictor\n### Anticipate failures and out-of-range temperatures in reefer containers (Carrier · StarCool)",
        "notice": (
            "A support tool for prioritising inspections. **It has only been tested on simulated data**: with your real "
            "logs, look at the evaluation table first. Files you upload are processed on the server and deleted after about "
            "an hour; if your logs are confidential, use the local version (see *Help*)."
        ),
        "tab_home": "🏠 Home",
        "tab_examples": "📊 Notebook examples",
        "tab_demo": "🧪 Demo with simulated data",
        "tab_logs": "📂 My logs",
        "demo_intro": (
            "Simulates Carrier and StarCool container trips with a Guayaquil climate (heat and more failures), trains the "
            "model and shows the results. It takes a couple of minutes."
        ),
        "n_label": "Number of simulated trips",
        "n_info": "More trips give more example failures, but take longer",
        "seed_label": "Random seed",
        "clim_label": "Simulation climate",
        "clim_gye": "Guayaquil (hot, more failures)",
        "clim_temp": "Temperate",
        "demo_btn": "Simulate, train and score",
        "logs_intro": (
            "Upload the logs exported from your containers (**CSV, TXT, TSV or LOG**, or a **ZIP** holding several). You "
            f"need **at least {MIN_CONTAINERS} containers** to train. The model learns from those logs and scores each "
            "container at its last reading."
        ),
        "files_label": "Container logs",
        "adv_label": "Advanced options",
        "brand_label": "Brand",
        "brand_auto": "Detect automatically",
        "brand_generic": "Generic",
        "unit_label": "Temperature unit",
        "unit_auto": "As in the file",
        "tolch_label": "Chilled cargo tolerance (± °C)",
        "tolfr_label": "Frozen cargo tolerance (± °C)",
        "map_label": "Column mapping (JSON, optional)",
        "map_info": 'Example: {"supply_temp": "Tsup1", "setpoint": "SP"}',
        "hdr_label": "Header row (optional)",
        "hdr_info": "Line number, starting at 0",
        "new_label": "Score new trips (optional)",
        "new_intro": (
            "If you upload files here, the model is trained on the ones above (history) and these new trips are scored. "
            "If not, the same logs used for training are scored."
        ),
        "new_files_label": "New trip logs",
        "analyze_btn": "Train and score",
        "h_eval": "### How well the model works",
        "eval_note": (
            "Computed with validation by container: no container is used for both training and testing. *Frequency* is the "
            "share of time the event happens; when it is low, look at **average precision**. *HIGH level* shows, if you act "
            "once risk passes 40 %, how many warnings are right and how many real events are caught."
        ),
        "eval_note_demo": "**This is simulated data:** it shows how the program works; it does not prove accuracy on your containers.",
        "h_fleet": "### Containers at highest risk",
        "fleet_label": "Risk ranking",
        "h_table": "### Fleet table",
        "h_detail": "### One container in detail",
        "container_label": "Container",
        "tl_label": "Container timeline",
        "dl_report": "Download report (CSV)",
        "dl_eval": "Download evaluation (CSV)",
        "dl_model": "Download model (.joblib)",
        "help_label": "Help: how to get the logs and read the results",
        "col_container": "Container",
        "col_brand": "Brand",
        "col_level": "Level",
        "col_exc12": "Excursion 12 h (%)",
        "col_alarm12": "Alarm 12 h (%)",
        "col_anomaly": "Anomaly (0-1)",
        "col_out": "Out of range",
        "col_reasons": "Reasons",
        "yes": "yes",
        "no": "no",
        "ev_target": "Target",
        "ev_pos": "Positive cases",
        "ev_prev": "Frequency (%)",
        "ev_auc": "AUC",
        "ev_ap": "Average precision",
        "ev_prec": "HIGH-level precision",
        "ev_rec": "HIGH-level recall",
        "ev_ep": "Episodes warned in advance",
        "ev_lead": "Median lead time (h)",
        "st_ok": "**{n} containers scored** (model trained on {nt}). **HIGH: {h}** · **MEDIUM: {m}** · LOW: {l}",
        "st_nodata": " · NO DATA: {k}",
        "st_in_sample": (
            "The same logs used for training were scored. To monitor future trips, train on the history and upload the new "
            "trips under “Score new trips”."
        ),
        "st_skipped": "{k} file(s) could not be read:",
        "st_ignored": "{k} file(s) were ignored because they are not CSV, TXT, TSV or LOG.",
        "err_no_files": "Upload at least one file.",
        "err_too_few": (
            f"**{{n}}** containers were read; at least **{MIN_CONTAINERS}** are needed to train. Check that the files have "
            "a date, a setpoint and an air temperature (see *Help*)."
        ),
        "err_too_many_files": f"Too many files (maximum {MAX_FILES}). Use the command line or the notebook for large fleets.",
        "err_too_big": f"Too much data for this server (maximum {MAX_CONTAINERS} containers and {MAX_ROWS:,} rows). Use the command line or the notebook.",
        "err_map": "The column-mapping JSON is not valid: {d}",
        "err_tol": "Tolerances must be between 0.5 and 10 °C.",
        "err_zip": "Could not open the ZIP “{d}”.",
        "err_unexpected": "An error occurred while processing the data: {d}",
        "p_sim": "Simulating trips…",
        "p_read": "Reading logs…",
        "p_train": "Training the model (the slow part)…",
        "p_score": "Scoring containers…",
        "footer": "Reefer Predictor · Interface in Spanish and English",
        "help": """
**How to get the logs out of each unit**

- **Carrier (DataCORDER):** open the DataCORDER file with DataLINE / DataVIEW, generate the raw data report
  (*Raw Data Report*) and save it with *Save Report As* as text or CSV. **`.dcx`** files are a proprietary binary format
  and cannot be read: they have to be exported.
- **StarCool (StarView):** connect to the unit, use *Retrieve from unit* and save the log as **CSV**.
- Menu names may differ between software versions. Any CSV or text file with a header row that includes date and time,
  setpoint and an air temperature (supply or return) will do.
- The container ID (for example `CMAU0296290`) is taken from the file header or its name.

**If your columns are not recognised**, open *Advanced options* and give the mapping as JSON (canonical name → exact
text of your header), for example `{"supply_temp": "Tsup1", "return_temp": "Tret", "setpoint": "SP"}`. Canonical
names: `setpoint`, `supply_temp`, `return_temp`, `ambient_temp`, `humidity`, `current_a`, `evap_temp`,
`suction_press`, `discharge_press`, `freq` (and others in the README).

**How to read the results**

- **HIGH level:** any probability ≥ 40 %, or already out of range, or a critical alarm in the last 24 h.
  **MEDIUM:** any probability ≥ 10 %, or any alarm in 24 h, or an extreme anomaly. **LOW:** none of those.
- Probabilities are calibrated to the failure rate of the fleet used for training. Excursions are rare, so 10 % is
  already several times the normal level.
- A full gray bar in the ranking means the container is **already out of range**: there is nothing to predict, act now.
- *Anomaly* measures how unusual current behaviour is compared with the fleet; it is not a failure probability.

**Limits and privacy**

- Only tested on simulated data; the StarCool alarm catalogue has not been verified against the official manual.
- This server is small and shared: at most """
        f"{MAX_CONTAINERS} containers and {MAX_FILES} files per run. Your files are deleted in about an hour and the model "
        """is not kept on the server.
- If your logs are confidential, run the tool on your own computer.
- The downloadable `.joblib` file is meant for the command line on your own computer. Never open `.joblib` files
  from third parties: they can run code.
""",
    },
}


def T(lang: str, key: str, **kw) -> str:
    s = TEXT[lang][key]
    return s.format(**kw) if kw else s


# ------------------------------------------------------------------- language-aware components
REG: list[tuple[object, dict]] = []  # (component, {property: text key or callable(lang)})


def reg(component, **props):
    REG.append((component, props))
    return component


def brand_choices(lang: str):
    return [(T(lang, "brand_auto"), "auto"), ("Carrier", "carrier"), ("StarCool", "starcool"), (T(lang, "brand_generic"), "generic")]


def unit_choices(lang: str):
    return [(T(lang, "unit_auto"), "auto"), ("°C", "C"), ("°F", "F")]


def climate_choices(lang: str):
    return [(T(lang, "clim_gye"), "guayaquil"), (T(lang, "clim_temp"), "temperate")]


def ui_texts(lang: str) -> list:
    out = []
    for comp, props in REG:
        kw = {}
        for prop, src in props.items():
            kw[prop] = src(lang) if callable(src) else T(lang, src)
        out.append(gr.update(**kw))
    return out


# ------------------------------------------------------------------------------ file handling
def _cleanup_old(root: Path = WORK_ROOT, age: int = KEEP_SECONDS) -> None:
    if not root.is_dir():
        return
    now = time.time()
    for d in root.iterdir():
        try:
            if d.is_dir() and now - d.stat().st_mtime > age:
                shutil.rmtree(d, ignore_errors=True)
        except OSError:
            pass


def _new_workdir() -> Path:
    WORK_ROOT.mkdir(parents=True, exist_ok=True)
    _cleanup_old()
    return Path(tempfile.mkdtemp(prefix="run_", dir=WORK_ROOT))


class InputError(Exception):
    """A problem with what the visitor gave us; ``key`` is a TEXT key."""

    def __init__(self, key: str, **kw):
        super().__init__(key)
        self.key, self.kw = key, kw


def _safe_name(name: str) -> str:
    """Only the last path component, no hidden/odd characters."""
    base = Path(str(name).replace("\\", "/")).name
    return "".join(c if (c.isalnum() or c in "._- ") else "_" for c in base).strip(" .") or "file"


def collect_files(paths, dest: Path) -> tuple[int, int]:
    """Copy uploads (and the contents of ZIPs) into ``dest``. Returns (files kept, files ignored).

    ZIP members are flattened to their file name, filtered by extension and size-limited, so a
    hostile archive cannot write outside ``dest``.
    """
    paths = [p for p in (paths or []) if p]
    if len(paths) > MAX_FILES:
        raise InputError("err_too_many_files")
    kept = ignored = 0
    for i, p in enumerate(paths):
        src = Path(p)
        ext = src.suffix.lower()
        if ext == ".zip":
            try:
                zf = zipfile.ZipFile(src)
            except zipfile.BadZipFile as exc:
                raise InputError("err_zip", d=src.name) from exc
            with zf:
                members = [m for m in zf.infolist() if not m.is_dir()]
                if len(members) > MAX_ZIP_MEMBERS or sum(m.file_size for m in members) > MAX_ZIP_BYTES:
                    raise InputError("err_too_big")
                for j, m in enumerate(members):
                    mname = _safe_name(m.filename)
                    if "__MACOSX" in m.filename or mname.startswith("._") or Path(mname).suffix.lower() not in ALLOWED_EXT:
                        ignored += 1
                        continue
                    out = dest / f"z{i}_{j}" / mname
                    out.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(m) as fin, open(out, "wb") as fout:
                        shutil.copyfileobj(fin, fout)
                    kept += 1
        elif ext in ALLOWED_EXT:
            out = dest / f"f{i}" / _safe_name(src.name)
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, out)
            kept += 1
        else:
            ignored += 1
    return kept, ignored


def _short(path: str) -> str:
    return Path(path).name


# ----------------------------------------------------------------------------------- analysis
def best_example(timelines: dict, horizon_h: int = 12):
    """Container whose excursion the model saw coming (risk rose before it left the range)."""
    best, best_lead = None, 0
    for cid, tl in timelines.items():
        exc = tl["exc_now"].to_numpy(bool)
        for i in np.flatnonzero(exc & ~np.r_[False, exc[:-1]]):
            if i < 48:
                continue
            before = tl["risk_exc_12"].iloc[max(0, i - horizon_h): i]
            calm = tl["risk_exc_12"].iloc[max(0, i - 48): max(0, i - horizon_h - 2)]
            if before.notna().any() and before.max() >= 0.10 and calm.max() < 0.10:
                lead = int((before.to_numpy() >= 0.10).sum())
                if lead > best_lead:
                    best, best_lead = cid, lead
    return best


def _fit_and_score(logs, cfg, new_logs, kind: str, workdir: Path, skipped, ignored, progress) -> dict:
    n_rows = sum(len(lg.readings) for lg in logs) + sum(len(lg.readings) for lg in (new_logs or []))
    if len(logs) + len(new_logs or []) > MAX_CONTAINERS or n_rows > MAX_ROWS:
        raise InputError("err_too_big")
    if len(logs) < MIN_CONTAINERS:
        raise InputError("err_too_few", n=len(logs), skipped=skipped)
    progress(0.35, desc=T_CUR("p_train"))
    model, _ferr = train(logs, cfg)
    progress(0.85, desc=T_CUR("p_score"))
    target = new_logs if new_logs else logs
    summary, timelines = model.score_logs(target, extra_languages=("es", "en"))
    model_path = workdir / "reefer_model.joblib"
    model.save(model_path)
    default = best_example(timelines) if kind == "demo" else None
    if default is None and len(summary):
        usable = summary[summary["level"] != "NO DATA"]
        default = (usable if len(usable) else summary)["container_id"].iloc[0]
    return {
        "kind": kind, "n_read": len(logs) + len(new_logs or []), "n_trained": len(logs),
        "scored_on": "new" if new_logs else "train",
        "skipped": skipped, "ignored": ignored,
        "summary": summary, "report": model.report_table(), "timelines": timelines,
        "dir": str(workdir), "model_path": str(model_path), "default_cid": default,
    }


def T_CUR(key: str) -> str:
    """Text in the language of the running request (set by ``set_language`` at its start)."""
    from reefer_predict.i18n import get_language

    return T(get_language(), key)


def _error_state(exc: Exception) -> dict:
    if isinstance(exc, InputError):
        return {"error": {"key": exc.key, **exc.kw}}
    return {"error": {"key": "err_unexpected", "d": f"{type(exc).__name__}: {exc}"}}


def run_demo(lang, n, seed, climate, progress=gr.Progress()):
    set_language(lang)
    workdir = None
    try:
        workdir = _new_workdir()
        progress(0.02, desc=T(lang, "p_sim"))
        simulate_dataset(workdir / "logs", n_containers=int(n), seed=int(seed), climate=climate)
        progress(0.2, desc=T(lang, "p_read"))
        logs, errors = load_logs(workdir / "logs")
        skipped = [(_short(f), m) for f, m in errors]
        return _fit_and_score(logs, FeatureConfig(), None, "demo", workdir, skipped, 0, progress)
    except Exception as exc:  # noqa: BLE001 - shown to the visitor, never a stack trace
        if workdir is not None:
            shutil.rmtree(workdir, ignore_errors=True)
        return _error_state(exc)


def run_files(lang, files, new_files, brand, unit, tol_ch, tol_fr, col_map_text, header_row, progress=gr.Progress()):
    set_language(lang)
    workdir = None
    try:
        files = files if isinstance(files, list) else ([files] if files else [])
        new_files = new_files if isinstance(new_files, list) else ([new_files] if new_files else [])
        if not files:
            raise InputError("err_no_files")
        if not (0.5 <= float(tol_ch or 0) <= 10 and 0.5 <= float(tol_fr or 0) <= 10):
            raise InputError("err_tol")
        kw: dict = {}
        if brand and brand != "auto":
            kw["brand"] = brand
        if unit and unit != "auto":
            kw["temp_unit"] = unit
        if col_map_text and col_map_text.strip():
            try:
                col_map = json.loads(col_map_text)
                if not isinstance(col_map, dict):
                    raise ValueError("{ ... }")
            except ValueError as exc:
                raise InputError("err_map", d=str(exc)) from exc
            kw["column_map"] = col_map
        if header_row not in (None, ""):
            kw["header_row"] = int(header_row)
        workdir = _new_workdir()
        progress(0.05, desc=T(lang, "p_read"))
        kept, ignored = collect_files(files, workdir / "history")
        if kept == 0:
            raise InputError("err_too_few", n=0, skipped=[])
        logs, errors = load_logs(workdir / "history", **kw)
        skipped = [(_short(f), m) for f, m in errors]
        new_logs = None
        if new_files:
            kept2, ignored2 = collect_files(new_files, workdir / "new")
            ignored += ignored2
            if kept2:
                new_logs, errors2 = load_logs(workdir / "new", **kw)
                skipped += [(_short(f), m) for f, m in errors2]
                new_logs = new_logs or None
        cfg = FeatureConfig(tol_chilled_c=float(tol_ch), tol_frozen_c=float(tol_fr))
        return _fit_and_score(logs, cfg, new_logs, "files", workdir, skipped, ignored, progress)
    except Exception as exc:  # noqa: BLE001
        if workdir is not None:
            shutil.rmtree(workdir, ignore_errors=True)
        return _error_state(exc)


# ----------------------------------------------------------------------------------- rendering
def _col(df: pd.DataFrame, name: str):
    return df[name] if name in df else pd.Series([np.nan] * len(df), index=df.index)


def risk_table(summary: pd.DataFrame, lang: str) -> pd.DataFrame:
    s = summary
    reasons = s[f"reasons_{lang}"] if f"reasons_{lang}" in s else _col(s, "reasons")
    yes, no = T(lang, "yes"), T(lang, "no")
    return pd.DataFrame({
        T(lang, "col_container"): _col(s, "container_id"),
        T(lang, "col_brand"): _col(s, "brand"),
        T(lang, "col_level"): _col(s, "level").map(level_label),
        T(lang, "col_exc12"): (_col(s, "risk_exc_12") * 100).round(0),
        T(lang, "col_alarm12"): (_col(s, "risk_alarm_12") * 100).round(0),
        T(lang, "col_anomaly"): _col(s, "anomaly").round(2),
        T(lang, "col_out"): _col(s, "in_excursion_now").map({True: yes, False: no}),
        T(lang, "col_reasons"): reasons,
    })


def eval_table(report: pd.DataFrame, lang: str) -> pd.DataFrame:
    r = report
    ep = []
    for a, b in zip(_col(r, "episodes_alerted_in_advance"), _col(r, "episodes")):
        ep.append("—" if pd.isna(a) or pd.isna(b) else f"{int(a)}/{int(b)}")
    return pd.DataFrame({
        T(lang, "ev_target"): _col(r, "target").map(target_label),
        T(lang, "ev_pos"): _col(r, "positives"),
        T(lang, "ev_prev"): (_col(r, "prevalence") * 100).round(1),
        T(lang, "ev_auc"): _col(r, "roc_auc").round(2),
        T(lang, "ev_ap"): _col(r, "avg_precision").round(2),
        T(lang, "ev_prec"): _col(r, "alert_precision").round(2),
        T(lang, "ev_rec"): _col(r, "alert_recall").round(2),
        T(lang, "ev_ep"): ep,
        T(lang, "ev_lead"): _col(r, "median_lead_time_h").round(1),
    })


def _png(make_fig) -> Image.Image:
    with PLOT_LOCK:
        fig = make_fig()
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=110, bbox_inches="tight")
        plt.close(fig)
    buf.seek(0)
    img = Image.open(buf)
    img.load()
    return img


def status_text(lang: str, st: dict) -> str:
    if "error" in st:
        e = dict(st["error"])
        key = e.pop("key")
        skipped = e.pop("skipped", [])
        msg = T(lang, key, **e)
        return msg + _skipped_lines(lang, skipped)
    s = st["summary"]
    counts = s["level"].value_counts()
    msg = T(lang, "st_ok", n=len(s), nt=st["n_trained"], h=int(counts.get("HIGH", 0)),
            m=int(counts.get("MEDIUM", 0)), l=int(counts.get("LOW", 0)))
    if counts.get("NO DATA", 0):
        msg += T(lang, "st_nodata", k=int(counts["NO DATA"]))
    parts = [msg]
    if st["scored_on"] == "train" and st["kind"] == "files":
        parts.append("\n\n> " + T(lang, "st_in_sample"))
    if st["ignored"]:
        parts.append("\n\n" + T(lang, "st_ignored", k=st["ignored"]))
    parts.append(_skipped_lines(lang, st["skipped"]))
    return "".join(parts)


def _skipped_lines(lang: str, skipped: list) -> str:
    if not skipped:
        return ""
    lines = [f"- `{name}`: {str(why)[:160]}" for name, why in skipped[:8]]
    more = f"\n- … (+{len(skipped) - 8})" if len(skipped) > 8 else ""
    return "\n\n" + T(lang, "st_skipped", k=len(skipped)) + "\n" + "\n".join(lines) + more


def _write_downloads(st: dict, lang: str) -> tuple[str, str]:
    d = Path(st["dir"])
    name_r = "informe_de_riesgo.csv" if lang == "es" else "risk_report.csv"
    name_e = "evaluacion_del_modelo.csv" if lang == "es" else "model_evaluation.csv"
    risk_table(st["summary"], lang).to_csv(d / name_r, index=False)
    eval_table(st["report"], lang).to_csv(d / name_e, index=False)
    return str(d / name_r), str(d / name_e)


def timeline_image(lang: str, st: dict, cid: str):
    set_language(lang)
    tl = st["timelines"].get(cid)
    if tl is None:
        return None
    return _png(lambda: container_timeline_chart(tl))


def container_choices(lang: str, st: dict):
    s = st["summary"]
    out = []
    for cid, lvl in zip(s["container_id"], s["level"]):
        if cid in st["timelines"]:
            out.append((f"{cid} · {level_label(lvl)}", cid))
    return out


def render(lang, st, current_cid=None):
    """Everything below the input tabs, from the stored results, in ``lang``."""
    set_language(lang)
    nothing = gr.update()
    if not st:
        return ("", gr.update(visible=False), nothing, nothing, nothing, nothing, nothing, nothing, nothing, nothing, nothing)
    status = status_text(lang, st)
    if "error" in st:
        return (status, gr.update(visible=False), nothing, nothing, nothing, nothing, nothing, nothing, nothing, nothing, nothing)
    note = T(lang, "eval_note") + (("\n\n" + T(lang, "eval_note_demo")) if st["kind"] == "demo" else "")
    fleet = _png(lambda: fleet_risk_chart(st["summary"], "risk_exc_12", top=12))
    choices = container_choices(lang, st)
    valid = {c for _, c in choices}
    cid = current_cid if current_cid in valid else st.get("default_cid")
    cid = cid if cid in valid else (choices[0][1] if choices else None)
    tl_img = timeline_image(lang, st, cid) if cid else None
    rep_path, eval_path = _write_downloads(st, lang)
    return (
        status,
        gr.update(visible=True),
        note,
        eval_table(st["report"], lang),
        gr.update(value=fleet),
        risk_table(st["summary"], lang),
        gr.update(choices=choices, value=cid, label=T(lang, "container_label")),
        gr.update(value=tl_img),
        gr.update(value=rep_path, label=T(lang, "dl_report")),
        gr.update(value=eval_path, label=T(lang, "dl_eval")),
        gr.update(value=st["model_path"], label=T(lang, "dl_model")),
    )


# ------------------------------------------------------------------------------------- layout
# (la página de inicio está en web_home.py; los estilos base y la galería de ejemplos, en web_ui.py)


def _home_blocks(es: str) -> None:
    """The presentation page: photo collage and the sections below it."""
    reg(gr.HTML(hero_html(es)), value=hero_html)
    reg(gr.HTML(home_html(es)), value=home_html)


def _work_tabs(es: str) -> dict:
    """Gallery, demo and "my logs" tabs (local use). Call inside ``gr.Tabs()``; returns what the event handlers need."""
    with gr.Tab(T(es, "tab_examples"), id="examples") as tab_examples:
        reg(tab_examples, label="tab_examples")
        reg(gr.Markdown(f"### {H[es]['gal_title']}"), value=lambda lang: f"### {H[lang]['gal_title']}")
        reg(gr.HTML(gallery_html(es)), value=gallery_html)

    with gr.Tab(T(es, "tab_demo"), id="demo") as tab_demo:
        reg(tab_demo, label="tab_demo")
        reg(gr.Markdown(T(es, "notice"), elem_classes="aviso"), value="notice")
        reg(gr.Markdown(T(es, "demo_intro")), value="demo_intro")
        with gr.Row():
            n_sl = reg(gr.Slider(12, 120, value=40, step=4, label=T(es, "n_label"), info=T(es, "n_info")),
                       label="n_label", info="n_info")
            seed_num = reg(gr.Number(value=11, precision=0, label=T(es, "seed_label")), label="seed_label")
            clim_dd = reg(gr.Dropdown(choices=climate_choices(es), value="guayaquil", label=T(es, "clim_label")),
                          label="clim_label", choices=climate_choices)
        demo_btn = reg(gr.Button(T(es, "demo_btn"), variant="primary"), value="demo_btn")

    with gr.Tab(T(es, "tab_logs"), id="logs") as tab_logs:
        reg(tab_logs, label="tab_logs")
        reg(gr.Markdown(T(es, "notice"), elem_classes="aviso"), value="notice")
        reg(gr.Markdown(T(es, "logs_intro")), value="logs_intro")
        files_in = reg(
            gr.File(label=T(es, "files_label"), file_count="multiple",
                    file_types=[".csv", ".txt", ".tsv", ".log", ".zip"]),
            label="files_label")
        with gr.Accordion(T(es, "adv_label"), open=False) as adv:
            reg(adv, label="adv_label")
            with gr.Row():
                brand_dd = reg(gr.Dropdown(choices=brand_choices(es), value="auto", label=T(es, "brand_label")),
                               label="brand_label", choices=brand_choices)
                unit_dd = reg(gr.Dropdown(choices=unit_choices(es), value="auto", label=T(es, "unit_label")),
                              label="unit_label", choices=unit_choices)
            with gr.Row():
                tolch = reg(gr.Number(value=2.0, minimum=0.5, maximum=10, label=T(es, "tolch_label")), label="tolch_label")
                tolfr = reg(gr.Number(value=3.0, minimum=0.5, maximum=10, label=T(es, "tolfr_label")), label="tolfr_label")
            map_tb = reg(gr.Textbox(lines=3, label=T(es, "map_label"), info=T(es, "map_info")),
                         label="map_label", info="map_info")
            hdr_num = reg(gr.Number(value=None, precision=0, label=T(es, "hdr_label"), info=T(es, "hdr_info")),
                          label="hdr_label", info="hdr_info")
        with gr.Accordion(T(es, "new_label"), open=False) as new_acc:
            reg(new_acc, label="new_label")
            reg(gr.Markdown(T(es, "new_intro")), value="new_intro")
            new_in = reg(
                gr.File(label=T(es, "new_files_label"), file_count="multiple",
                        file_types=[".csv", ".txt", ".tsv", ".log", ".zip"]),
                label="new_files_label")
        analyze_btn = reg(gr.Button(T(es, "analyze_btn"), variant="primary"), value="analyze_btn")
        with gr.Accordion(T(es, "help_label"), open=False) as help_acc:
            reg(help_acc, label="help_label")
            reg(gr.Markdown(TEXT[es]["help"]), value="help")
    return dict(n_sl=n_sl, seed_num=seed_num, clim_dd=clim_dd, demo_btn=demo_btn, files_in=files_in, new_in=new_in,
                brand_dd=brand_dd, unit_dd=unit_dd, tolch=tolch, tolfr=tolfr, map_tb=map_tb, hdr_num=hdr_num,
                analyze_btn=analyze_btn)


def _results_section(es: str) -> dict:
    """Status line and results (evaluation, ranking, table, one container, downloads) shown below the tabs."""
    status_md = gr.Markdown("")
    with gr.Column(visible=False) as results:
        reg(gr.Markdown(T(es, "h_eval")), value="h_eval")
        eval_note = gr.Markdown("")
        eval_df = gr.Dataframe(interactive=False, wrap=True, max_height=320,
                               column_widths=[150, 100, 110, 80, 110, 120, 130, 130, 130])
        reg(gr.Markdown(T(es, "h_fleet")), value="h_fleet")
        fleet_img = gr.Image(type="pil", interactive=False, show_label=False)
        reg(gr.Markdown(T(es, "h_table")), value="h_table")
        table_df = gr.Dataframe(interactive=False, wrap=True, max_height=420,
                                column_widths=[130, 90, 80, 120, 110, 110, 120, 520])
        reg(gr.Markdown(T(es, "h_detail")), value="h_detail")
        cont_dd = gr.Dropdown(choices=[], label=T(es, "container_label"), filterable=True)
        tl_img = gr.Image(type="pil", interactive=False, show_label=False)
        with gr.Row():
            dl_report = gr.DownloadButton(T(es, "dl_report"))
            dl_eval = gr.DownloadButton(T(es, "dl_eval"))
            dl_model = gr.DownloadButton(T(es, "dl_model"))
    return dict(status_md=status_md, results=results, eval_note=eval_note, eval_df=eval_df, fleet_img=fleet_img,
                table_df=table_df, cont_dd=cont_dd, tl_img=tl_img, dl_report=dl_report, dl_eval=dl_eval, dl_model=dl_model)


def build_app(show_tools: bool | None = None) -> gr.Blocks:
    """The web app. With ``show_tools`` it has four tabs (home, examples, demo, my logs); without, it is just the home page."""
    REG.clear()
    es = "es"
    tools = SHOW_TOOLS if show_tools is None else show_tools

    with gr.Blocks(title="Reefer Predictor · Carrier y StarCool", delete_cache=(1800, 3600)) as demo:
        state = gr.State(None)

        with gr.Row():
            with gr.Column(scale=4):
                reg(gr.HTML(brandbar_html(es)), value=brandbar_html)
            with gr.Column(scale=1, min_width=220):
                lang_radio = gr.Radio(
                    choices=[("Español", "es"), ("English", "en")], value="es",
                    label="Idioma / Language", elem_id="lang-box",
                )

        if tools:
            with gr.Tabs():
                with gr.Tab(T(es, "tab_home"), id="home") as tab_home:
                    reg(tab_home, label="tab_home")
                    _home_blocks(es)
                w = _work_tabs(es)
            r = _results_section(es)
        else:
            _home_blocks(es)  # presentation only: no tabs, nothing to upload or run

        reg(gr.Markdown(T(es, "footer"), elem_id="footer"), value="footer")
        ui_components = [c for c, _ in REG]

        if not tools:
            lang_radio.change(lambda lang: ui_texts(lang), inputs=lang_radio, outputs=ui_components, show_progress="hidden")
        else:
            result_outputs = [r["status_md"], r["results"], r["eval_note"], r["eval_df"], r["fleet_img"], r["table_df"],
                              r["cont_dd"], r["tl_img"], r["dl_report"], r["dl_eval"], r["dl_model"]]

            def on_lang(lang, st, cid):
                return ui_texts(lang) + list(render(lang, st, cid))

            lang_radio.change(on_lang, inputs=[lang_radio, state, r["cont_dd"]], outputs=ui_components + result_outputs,
                              show_progress="hidden")

            w["demo_btn"].click(run_demo, inputs=[lang_radio, w["n_sl"], w["seed_num"], w["clim_dd"]], outputs=state,
                                concurrency_id="heavy", concurrency_limit=1).then(
                render, inputs=[lang_radio, state], outputs=result_outputs)
            w["analyze_btn"].click(
                run_files,
                inputs=[lang_radio, w["files_in"], w["new_in"], w["brand_dd"], w["unit_dd"], w["tolch"], w["tolfr"],
                        w["map_tb"], w["hdr_num"]],
                outputs=state, concurrency_id="heavy", concurrency_limit=1,
            ).then(render, inputs=[lang_radio, state], outputs=result_outputs)
            r["cont_dd"].input(timeline_image, inputs=[lang_radio, state, r["cont_dd"]], outputs=r["tl_img"],
                               show_progress="minimal")

    demo.queue(max_size=8)
    return demo


demo = build_app()

if __name__ == "__main__":
    THEME = gr.themes.Soft(
        primary_hue="cyan", secondary_hue="orange", neutral_hue="slate", text_size="lg", radius_size="md",
        font=["Barlow", "ui-sans-serif", "system-ui", "Segoe UI", "sans-serif"],
    ).set(
        button_primary_background_fill="#0f1f2b", button_primary_background_fill_hover="#16323f",
        button_primary_text_color="#ffffff",
        button_primary_background_fill_dark="#14a3c7", button_primary_background_fill_hover_dark="#1fb6dc",
        button_primary_text_color_dark="#04202a",
        block_label_text_color="#0b5f78",
    )
    footer = None if SHOW_TOOLS else ["gradio", "settings"]  # presentation only: no "Use via API" link
    demo.launch(theme=THEME, css=CSS + HOME_CSS, head=FONTS_HEAD, max_file_size="40mb", ssr_mode=False,
                footer_links=footer)
