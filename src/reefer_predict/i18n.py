"""Interface language. Spanish is the default; English is available.

Choose with ``reefer_predict.i18n.set_language("en")``, the environment variable
``REEFER_LANG=en`` or the command-line option ``--lang en``.

Only what a person reads is translated (messages, report headings, chart text). The Python
API keeps stable English names (``summary["level"]``, ``risk_exc_12``...); use
``localize_summary`` to get the Spanish-headed table that the command line writes.
"""
from __future__ import annotations

import os
from contextlib import contextmanager
from contextvars import ContextVar

import pandas as pd

LANGS = ("es", "en")
_default = os.environ.get("REEFER_LANG", "es").lower()
if _default not in LANGS:
    _default = "es"

# The language lives in a ContextVar, not a plain global: a web app serves several visitors at
# the same time, each in their own language, and one visitor's choice must not leak to another.
# For the command line (one thread) it behaves exactly like a global.
_lang_var: ContextVar[str] = ContextVar("reefer_lang", default=_default)


def set_language(lang: str) -> None:
    if lang not in LANGS:
        raise ValueError(f"language must be one of {LANGS}")
    _lang_var.set(lang)


def get_language() -> str:
    return _lang_var.get()


@contextmanager
def language(lang: str):
    """Temporarily use another language: ``with language("en"): ...``."""
    if lang not in LANGS:
        raise ValueError(f"language must be one of {LANGS}")
    token = _lang_var.set(lang)
    try:
        yield
    finally:
        _lang_var.reset(token)


# key -> (español, english)
_M: dict[str, tuple[str, str]] = {
    # ------------------------------------------------------------------ errors / warnings
    "err.no_header": (
        "No se encontró una fila de encabezado con una columna de fecha/hora y al menos otras dos columnas conocidas. "
        "Abra el archivo, anote la fila del encabezado y use header_row= y/o column_map=.",
        "Could not find a header row with a date/time column and at least two other known columns. "
        "Open the file, note the header row, and pass header_row= and/or column_map=.",
    ),
    "err.no_rows": ("Se encontró el encabezado pero el archivo no tiene filas de datos.", "Header found but the file has no data rows."),
    "err.no_date": ("No se encontró una columna de fecha.", "No date column found."),
    "err.map_missing": (
        "column_map: no hay ningún encabezado llamado {target!r} (encabezados: {headers})",
        "column_map: no header named {target!r} (headers: {headers})",
    ),
    "err.dcx": (
        "'{name}' es un archivo .dcx de Carrier DataCORDER: un formato binario propietario que este programa no "
        "decodifica. Ábralo en Carrier DataLINE / DataVIEW (o en Copeland LogView), genere el informe 'Raw Data Report', "
        "use 'Save Report As' (guardar informe como) o exporte a un archivo de texto/CSV, y lea ese archivo.",
        "'{name}' is a Carrier DataCORDER .dcx file: a proprietary binary format that this package does not decode. "
        "Open it in Carrier DataLINE / DataVIEW (or Copeland LogView), generate the Raw Data Report, use "
        "'Save Report As' (or export) to a text/CSV file, and read that file instead.",
    ),
    "warn.bad_ts": ("se omitieron {n} filas con fecha/hora ilegible", "{n} rows with unreadable timestamps were skipped"),
    "warn.unit": (
        "la mediana de {name} es {med:.0f}: revise la unidad de temperatura (use temp_unit='F' o 'C')",
        "{name} median is {med:.0f}: check the temperature unit (use temp_unit='F' or 'C')",
    ),
    "warn.missing_cols": ("faltan columnas clave: {cols}", "missing key columns: {cols}"),
    "err.no_readings": ("{cid}: no hay lecturas", "{cid}: no readings"),
    "err.needs_temp": (
        "{cid}: se necesita supply_temp y/o return_temp (temperatura de suministro y/o de retorno)",
        "{cid}: needs supply_temp and/or return_temp",
    ),
    "err.too_few": (
        "Se necesitan registros de al menos 6 contenedores para entrenar; solo hay {n} utilizables.",
        "Need logs from at least 6 containers to train; got {n} usable.",
    ),
    "err.no_usable_temp": ("no hay lecturas de temperatura utilizables", "no usable temperature readings"),
    # ------------------------------------------------------------------ levels
    "lvl.LOW": ("BAJO", "LOW"),
    "lvl.MEDIUM": ("MEDIO", "MEDIUM"),
    "lvl.HIGH": ("ALTO", "HIGH"),
    "lvl.NO DATA": ("SIN DATOS", "NO DATA"),
    # ------------------------------------------------------------------ explanations
    "ex.err_ctrl": ("temperatura de control vs consigna (ahora)", "control temp vs setpoint (now)"),
    "ex.err_ctrl_mean6": ("temperatura de control vs consigna (promedio 6 h)", "control temp vs setpoint (6 h avg)"),
    "ex.err_ctrl_slope6": ("tendencia de la temperatura de control", "control temp trend"),
    "ex.delta_air_mean6": ("diferencia retorno-suministro de aire (promedio 6 h)", "return-supply air difference (6 h avg)"),
    "ex.delta_air_trend": ("la diferencia retorno-suministro sube respecto a 24 h", "return-supply difference rising vs 24 h"),
    "ex.rel_current_a_6": ("corriente del compresor vs su base", "compressor current vs own baseline"),
    "ex.rel_suction_press_6": ("presión de succión vs su base", "suction pressure vs own baseline"),
    "ex.rel_discharge_press_6": ("presión de descarga vs su base", "discharge pressure vs own baseline"),
    "ex.rel_freq_6": ("frecuencia del compresor vs su base", "compressor frequency vs own baseline"),
    "ex.alarm_24h": ("alarmas en las últimas 24 h", "alarms in last 24 h"),
    "ex.err_ctrl_std6": ("inestabilidad de temperatura (6 h)", "temperature instability (6 h)"),
    "ex.exc_now": ("excursión de temperatura en curso", "temperature excursion in progress"),
    "ex.none": ("sin señales inusuales", "no unusual signal"),
    "ex.usual": ("habitual", "usual"),
    # ------------------------------------------------------------------ charts
    "ch.fleet_title": (
        "Probabilidad de excursión de temperatura y de alarma\nen las próximas {h} h (los {n} contenedores con más riesgo)",
        "Chance of a temperature excursion and of an alarm\nwithin {h} h (top {n} containers)",
    ),
    "ch.bar_exc": ("excursión de temperatura", "temperature excursion"),
    "ch.bar_alarm": ("alarma del equipo", "equipment alarm"),
    "ch.fleet_note": (
        "Barra gris llena = ya está fuera de rango. El nivel también pesa alarmas y anomalías; debajo va la señal más inusual.",
        "Full gray bar = already out of range. The level also weighs alarms and anomalies; the most unusual signal is shown below.",
    ),
    "ch.out_of_range": ("fuera de rango ahora", "out of range now"),
    "ch.c_from_sp": ("°C respecto a la consigna", "°C from setpoint"),
    "ch.allowed": ("permitido\n±{tol:g} °C", "allowed\n±{tol:g} °C"),
    "ch.excursion": (" excursión", " excursion"),
    "ch.tl_title": ("{cid}  (consigna {sp:g} °C)", "{cid}  (setpoint {sp:g} °C)"),
    "ch.ambient": ("ambiente °C", "ambient °C"),
    "ch.heat_line": ("estrés térmico\n30 °C", "heat stress\n30 °C"),
    "ch.alarms_active": ("alarmas activas en las últimas 24 h", "alarms active in last 24 h"),
    "ch.s_exc6": ("excursión en las próximas 6 h", "excursion within 6 h"),
    "ch.s_exc24": ("excursión en las próximas 24 h", "excursion within 24 h"),
    "ch.s_alarm12": ("primera alarma en las próximas 12 h", "first alarm within 12 h"),
    "ch.watch": ("vigilar", "watch"),
    "ch.alert": ("alerta", "alert"),
    "ch.risk": ("riesgo", "risk"),
    # ------------------------------------------------------------------ command line
    "cli.desc": (
        "Lee los registros de datos de contenedores refrigerados Carrier y StarCool y predice excursiones de "
        "temperatura y alarmas.",
        "Read Carrier and StarCool reefer data logs and predict temperature excursions and alarms.",
    ),
    "cli.h.simulate": ("escribe registros simulados Carrier/StarCool para pruebas", "write simulated Carrier/StarCool logs for testing"),
    "cli.h.inspect": ("muestra lo que el lector entendió de un archivo o carpeta de registros", "show what the reader understood from a log file or folder"),
    "cli.h.train": ("entrena el modelo con una carpeta de registros", "train on a folder of logs"),
    "cli.h.score": ("evalúa una carpeta de registros con un modelo entrenado", "score a folder of logs with a trained model"),
    "cli.a.lang": ("idioma de la interfaz (por defecto: es)", "interface language (default: es)"),
    "cli.a.out_sim": ("carpeta donde se escriben los registros simulados", "folder for the simulated logs"),
    "cli.a.n": ("cantidad de contenedores a simular", "number of containers to simulate"),
    "cli.a.seed": ("semilla aleatoria", "random seed"),
    "cli.a.climate": ("clima de la simulación (por defecto: guayaquil)", "simulation climate (default: guayaquil)"),
    "cli.a.path": ("archivo o carpeta de registros", "log file or folder"),
    "cli.a.brand": ("fuerza el formato en vez de detectarlo", "force the format instead of auto-detecting"),
    "cli.a.unit": ("fuerza la unidad de temperatura (por defecto: la que indique el archivo)", "force the temperature unit (default: read from the file)"),
    "cli.a.map": (
        "archivo JSON que asigna nombres canónicos a sus encabezados, p. ej. {\"supply_temp\": \"Tsup1\"}",
        "JSON file mapping canonical names to your header names, e.g. {\"supply_temp\": \"Tsup1\"}",
    ),
    "cli.a.header_row": ("número de línea (desde 0) de la fila de encabezado", "0-based line number of the header row"),
    "cli.a.logs": ("carpeta con los registros", "folder with the logs"),
    "cli.a.model_out": ("archivo donde se guarda el modelo", "where to save the model"),
    "cli.a.report": ("guarda además la tabla de evaluación en CSV", "also save the evaluation table as CSV"),
    "cli.a.step": ("minutos por paso de la cuadrícula común de tiempo", "minutes per step of the common time grid"),
    "cli.a.tol_chilled": ("°C respecto a la consigna que cuentan como excursión (carga refrigerada)", "deg C from setpoint that counts as an excursion (chilled)"),
    "cli.a.tol_frozen": ("°C respecto a la consigna que cuentan como excursión (carga congelada)", "deg C from setpoint that counts as an excursion (frozen)"),
    "cli.a.model_in": ("modelo entrenado (.joblib)", "trained model (.joblib)"),
    "cli.a.report_out": ("archivo CSV del informe de riesgo", "CSV file for the risk report"),
    "cli.a.timelines": ("carpeta para las líneas de tiempo de riesgo por contenedor (CSV)", "folder for per-container risk timelines (CSV)"),
    "cli.sim_done": ("Se escribieron {n} viajes simulados en {out} (clima: {climate})", "Wrote {n} simulated trips to {out} ({climate} climate)"),
    "cli.read_n": ("Se leyeron {n} contenedores", "Read {n} containers"),
    "cli.skipped": ("OMITIDO {what}: {why}", "SKIPPED {what}: {why}"),
    "cli.insp_line": ("cada {m} min", "every {m} min"),
    "cli.insp_cols": ("    columnas: {v}", "    columns: {v}"),
    "cli.insp_events": ("    eventos : {v}", "    events : {v}"),
    "cli.none": ("ninguno", "none"),
    "cli.warning": ("    ADVERTENCIA: {w}", "    WARNING: {w}"),
    "cli.not_trained": ("No se entrenaron (muy pocos ejemplos): {d}", "Not trained (too few examples): {d}"),
    "cli.model_saved": ("Modelo guardado en {path}", "Model saved to {path}"),
    "cli.report_saved": ("\nSe escribió {path}", "\nWrote {path}"),
    "cli.fleet_header": (
        "\nResumen de la flota: {n_high} ALTO, {n_med} MEDIO, {n_low} BAJO",
        "\nFleet summary: {n_high} HIGH, {n_med} MEDIUM, {n_low} LOW",
    ),
}

# internal English column -> Spanish heading (for tables shown to people)
_COLS = {
    "container_id": "contenedor", "brand": "marca", "as_of": "fecha_hora", "trip_hours": "horas_de_viaje",
    "setpoint": "consigna_c", "control_temp_error": "error_temp_control_c", "in_excursion_now": "en_excursion_ahora",
    "risk_exc_6": "riesgo_exc_6h", "risk_exc_12": "riesgo_exc_12h", "risk_exc_24": "riesgo_exc_24h",
    "risk_alarm_6": "riesgo_alarma_6h", "risk_alarm_12": "riesgo_alarma_12h", "risk_alarm_24": "riesgo_alarma_24h",
    "anomaly": "anomalia", "level": "nivel", "reasons": "motivos",
    # training report
    "target": "objetivo", "rows": "filas", "positives": "positivos", "prevalence": "prevalencia",
    "containers_with_positives": "contenedores_con_positivos", "roc_auc": "auc_roc", "avg_precision": "precision_media",
    "watch_precision": "vigilar_precision", "watch_recall": "vigilar_sensibilidad", "watch_alert_share": "vigilar_proporcion_alertas",
    "alert_precision": "alerta_precision", "alert_recall": "alerta_sensibilidad", "alert_alert_share": "alerta_proporcion_alertas",
    "episodes": "episodios", "episodes_alerted_in_advance": "episodios_avisados_antes", "episode_recall": "sensibilidad_episodios",
    "median_lead_time_h": "anticipacion_mediana_h", "alert_row_rate": "tasa_de_alertas",
}

_TARGETS = {"exc": ("excursión", "excursion"), "alarm": ("alarma", "alarm")}


def t(key: str, **kw) -> str:
    es, en = _M[key]
    msg = es if get_language() == "es" else en
    return msg.format(**kw) if kw else msg


def level_label(level: str) -> str:
    return t(f"lvl.{level}") if f"lvl.{level}" in _M else level


def target_label(key: str) -> str:
    """'exc_12' -> 'excursión ≤12 h' / 'excursion ≤12 h'."""
    kind, h = key.split("_")
    return f"{_TARGETS[kind][0 if get_language() == 'es' else 1]} ≤{h} h"


def localize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Rename English column names to Spanish when the interface language is Spanish."""
    if get_language() != "es":
        return df
    return df.rename(columns={c: _COLS.get(c, c) for c in df.columns})


def localize_summary(summary: pd.DataFrame) -> pd.DataFrame:
    """The risk table as a person should read it: level words and headings in the interface language."""
    out = summary.copy()
    if "level" in out:
        out["level"] = out["level"].map(level_label)
    return localize_columns(out)


def localize_report(report: pd.DataFrame) -> pd.DataFrame:
    out = report.copy()
    if "target" in out:
        out["target"] = out["target"].map(target_label)
    return localize_columns(out)


_MONTHS_ES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def format_day(ts) -> str:
    ts = pd.Timestamp(ts)
    if get_language() == "es":
        return f"{ts.day:02d} {_MONTHS_ES[ts.month - 1]}"
    return ts.strftime("%d %b")
