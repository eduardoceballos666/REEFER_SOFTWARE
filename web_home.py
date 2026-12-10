"""Reefer Predictor - página de inicio de la web: presenta el software, para qué sirve y cómo funciona (ES / EN).

Solo contiene texto, HTML y CSS. Los textos salen del README del repositorio; los números del ejemplo (la ficha y la
tabla del informe) son filas reales de la corrida del cuaderno con 80 viajes simulados (clima de Guayaquil, semilla 11).
Las fotos se cargan del repositorio de GitHub (ver ``web_ui.RAW``).
"""
from __future__ import annotations

import re
from html import escape

from web_ui import FOTOS, GITHUB_URL, NOTEBOOK_URL

NAME = "Reefer Predictor"

# Tipografías: Barlow (cuerpo) y Barlow Condensed (títulos) imitan la señalética de patio y puerto;
# Saira Stencil One solo se usa en el número de contenedor.
FONTS_HEAD = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700'
    "&family=Barlow+Condensed:wght@600;700;800&family=Saira+Stencil+One&display=swap\" rel=\"stylesheet\">"
)

_RAW_CSS = """
.rp-bar {display: flex; align-items: center; gap: 12px; padding: 4px 2px 2px;}
.rp-mark {font-family: var(--rp-stencil); background: var(--rp-ink); color: #fff; padding: 4px 10px 3px; border-radius: 6px;
    font-size: 1.3rem; letter-spacing: .04em; line-height: 1.2; border: 2px solid #14a3c7;}
.rp-bar b {font-family: var(--rp-head); font-size: 1.7rem; font-weight: 800; color: var(--body-text-color); letter-spacing: .01em;}

/* ---- encabezado */
.rp-hero {position: relative; overflow: hidden; border-radius: 20px; color: #fff; padding: 46px 46px 42px;
    display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(0, .9fr); gap: 40px; align-items: center;
    background: repeating-linear-gradient(90deg, rgba(255,255,255,.055) 0 3px, transparent 3px 28px),
                linear-gradient(135deg, #0f1f2b 0%, #15303e 62%, #0e4a5b 100%);
    box-shadow: 0 12px 34px rgba(15, 31, 43, .35);}
.rp-hero h1 {font-family: var(--rp-head) !important; font-weight: 800 !important; font-size: clamp(3.6rem, 8.4vw, 6.4rem) !important;
    line-height: .9 !important; margin: 0 0 20px !important; color: #fff !important; letter-spacing: -.005em; border: 0 !important; padding: 0 !important;}
.rp-lead {font-size: 1.38rem !important; line-height: 1.5 !important; max-width: 31em; color: #e6f4f7 !important; margin: 0 0 20px !important;}
.rp-points {list-style: none !important; padding: 0 !important; margin: 0 0 24px !important; display: grid; gap: 8px; font-size: 1.14rem;}
.rp-points li {display: flex; gap: 12px; align-items: baseline; margin: 0 !important; padding: 0 !important; list-style: none !important;
    color: #d6eaf0 !important; font-size: 1.14rem !important; line-height: 1.4 !important;}
.rp-points li::before {content: ""; flex: none; width: 10px; height: 10px; border-radius: 2px; background: #14a3c7; transform: translateY(1px);}
.rp-links a {color: #a5e8f7 !important; font-weight: 600; font-size: 1.08rem; text-decoration: underline; text-underline-offset: 4px; margin-right: 22px;}

/* ficha de inspección */
.rp-ficha {background: #f3f8f9; color: #0f1f2b; border-radius: 10px; padding: 22px 24px 18px; transform: rotate(1.4deg);
    box-shadow: 0 16px 36px rgba(0, 0, 0, .38); border-left: 10px solid #14a3c7; position: relative;}
.rp-ficha-top {display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-start; gap: 10px 12px; margin-bottom: 2px;}
.rp-id {font-family: var(--rp-stencil); font-size: clamp(1.5rem, 2.9vw, 2.15rem); line-height: 1.1; letter-spacing: .05em; color: #0f1f2b; white-space: nowrap;}
.rp-stamp {font-family: var(--rp-head); font-weight: 800; font-size: 1.7rem; line-height: 1; padding: 5px 12px 4px; border: 3px solid currentColor;
    border-radius: 6px; transform: rotate(-6deg); letter-spacing: .06em; flex: none;}
.rp-lv-HIGH {color: #c93a28;}
.rp-lv-MEDIUM {color: #b86a0a;}
.rp-lv-LOW {color: #1f7a52;}
.rp-meta {font-size: 1.05rem; color: #3b4f5c !important; margin: 6px 0 14px;}
.rp-big {font-family: var(--rp-head); font-weight: 800; font-size: 4.4rem; line-height: .9; color: #c93a28;}
.rp-bigtxt {font-size: 1.1rem !important; line-height: 1.35 !important; color: #0f1f2b !important; margin: 6px 0 14px !important; max-width: 22em;}
.rp-why {margin: 0 0 12px !important; padding: 12px 0 0 !important; border-top: 1px dashed #9db3bd; list-style: none !important; display: grid; gap: 6px;}
.rp-why li {margin: 0 !important; padding: 0 !important; list-style: none !important; font-size: 1.04rem !important; line-height: 1.4 !important; color: #1c3340 !important;}
.rp-ficha p, .rp-ficha div {line-height: 1.35;}
.rp-note {font-size: .92rem !important; color: #4d6270 !important; margin: 0 !important; line-height: 1.4 !important;}

/* ---- secciones */
.rp-sec {display: grid; grid-template-columns: minmax(0, .8fr) minmax(0, 2.2fr); gap: 12px 40px; padding: 44px 4px 40px;
    border-top: 1px solid var(--border-color-primary);}
.rp-sec:first-child {border-top: 0;}
.rp-sec h2 {font-family: var(--rp-head) !important; font-weight: 800 !important; font-size: 2.5rem !important; line-height: 1 !important;
    margin: 0 !important; color: var(--body-text-color) !important; border: 0 !important; padding: 0 !important;}
.rp-body {min-width: 0;}
.rp-body p {font-size: 1.14rem; line-height: 1.65; max-width: 44em; margin: 0 0 12px; color: var(--body-text-color);}
.rp-body p.rp-small {font-size: .98rem; opacity: .85;}
.rp-qa {display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 26px 34px; margin-top: 18px;}
.rp-qa h3 {font-family: var(--rp-head) !important; font-weight: 700 !important; font-size: 1.75rem !important; line-height: 1.05 !important;
    margin: 0 0 6px !important; padding: 0 !important; border: 0 !important; color: var(--body-text-color) !important;}
.rp-qa p {margin: 0; font-size: 1.1rem; line-height: 1.55;}

/* tabla del informe */
.rp-tablewrap {overflow-x: auto; margin-top: 14px; border: 1px solid var(--border-color-primary); border-radius: 12px;}
.rp-table {display: table !important; table-layout: auto !important; border-collapse: collapse !important; width: 100% !important; min-width: 640px;
    font-size: 1rem; margin: 0 !important; border: 0 !important;}
.rp-table th {text-align: left; font-weight: 700; padding: 11px 14px !important; background: rgba(20, 163, 199, .13); color: var(--body-text-color);
    border: 0 !important; border-bottom: 2px solid #14a3c7 !important; padding-left: 10px !important; padding-right: 10px !important; font-size: .95rem; line-height: 1.25; vertical-align: bottom;}
.rp-table td {padding: 13px 10px !important; border: 0 !important; border-top: 1px solid var(--border-color-primary) !important; vertical-align: middle;
    color: var(--body-text-color); height: auto !important; word-break: normal !important; overflow-wrap: normal !important;}
.rp-table tbody tr:first-child td {border-top: 0 !important;}
.rp-table td:last-child {min-width: 190px; line-height: 1.4;}
.rp-table .rp-cid {font-family: var(--rp-stencil); letter-spacing: .03em; font-size: 1rem; white-space: nowrap;}
.rp-table .rp-num {text-align: right; white-space: nowrap; font-variant-numeric: tabular-nums;}
.rp-table th.rp-num {text-align: right;}
.rp-pill {display: inline-block; font-family: var(--rp-head); font-weight: 800; letter-spacing: .05em; font-size: 1.05rem; padding: 2px 11px 1px;
    border-radius: 5px; color: #fff;}
.rp-pill.rp-HIGH {background: #c93a28;}
.rp-pill.rp-MEDIUM {background: #ee8b1f; color: #0f1f2b;}
.rp-pill.rp-LOW {background: #1f7a52;}

/* cómo funciona: sí es una secuencia, por eso va numerada */
.rp-steps {list-style: none; margin: 14px 0 0; padding: 0; display: grid; gap: 0; counter-reset: none;}
.rp-steps li {display: grid; grid-template-columns: 52px minmax(0, 1fr); gap: 4px 16px; padding: 0 0 22px; position: relative; margin: 0;}
.rp-steps li:not(:last-child)::after {content: ""; position: absolute; left: 20px; top: 44px; bottom: 2px; width: 2px; background: rgba(20, 163, 199, .45);}
.rp-n {font-family: var(--rp-head); font-weight: 800; font-size: 1.6rem; width: 42px; height: 42px; border-radius: 50%; background: var(--rp-ink); color: #fff;
    display: grid; place-items: center; line-height: 1;}
.rp-steps h3 {font-family: var(--rp-head) !important; font-weight: 700 !important; font-size: 1.55rem !important; margin: 4px 0 3px !important;
    padding: 0 !important; border: 0 !important; color: var(--body-text-color) !important;}
.rp-steps p {margin: 0; font-size: 1.1rem; line-height: 1.6;}
.rp-tools {display: flex; flex-wrap: wrap; gap: 8px; margin: 6px 0 0 !important; padding: 0 !important; list-style: none !important;}
.rp-tools li {margin: 0 !important; list-style: none !important; padding: 5px 13px; border-radius: 999px; border: 1px solid var(--border-color-primary); font-weight: 600; font-size: 1rem;
    background: var(--background-fill-secondary); color: var(--body-text-color);}
.rp-toolslabel {font-weight: 700; font-size: 1.05rem; margin: 18px 0 2px !important;}

/* equipos */
.rp-eq {display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 22px; margin: 16px 0 6px;}
.rp-eq figure {margin: 0; border-radius: 14px; overflow: hidden; border: 1px solid var(--border-color-primary); background: var(--background-fill-secondary);}
.rp-photo {position: relative; aspect-ratio: 16 / 10; background: linear-gradient(135deg, #cfe6f5, #eaf6fb); display: grid; place-items: center; font-size: 3.6rem;}
.rp-photo img {position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; display: block;}
.rp-eq figcaption {padding: 14px 18px 16px;}
.rp-eq h3 {font-family: var(--rp-head) !important; font-weight: 800 !important; font-size: 1.7rem !important; margin: 0 0 2px !important; padding: 0 !important;
    border: 0 !important; color: var(--body-text-color) !important;}
.rp-eq .rp-prod {font-weight: 700; color: #0b6f8a; font-size: 1.02rem; margin: 0 0 6px;}
.rp-eq p {margin: 0 0 6px; font-size: 1.06rem; line-height: 1.55;}
.rp-eq small {display: block; opacity: .75; font-size: .88rem; margin-top: 6px;}

/* calor */
.rp-band {margin: 8px 0; border-radius: 20px; color: #fff; padding: 38px 42px; display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); gap: 34px; align-items: center;
    background: repeating-linear-gradient(90deg, rgba(255,255,255,.05) 0 3px, transparent 3px 28px), linear-gradient(135deg, #0f1f2b 0%, #3a2418 100%);}
.rp-band h2 {font-family: var(--rp-head) !important; font-weight: 800 !important; font-size: 2.6rem !important; line-height: 1 !important; margin: 0 0 12px !important;
    color: #fff !important; border: 0 !important; padding: 0 !important;}
.rp-band p {font-size: 1.14rem !important; line-height: 1.6 !important; color: #f3e6dc !important; margin: 0 0 10px !important;}
.rp-scale {padding: 4px 0 0;}
.rp-scale-cap {font-weight: 600; font-size: 1rem; color: #fff !important; margin-bottom: 10px;}
.rp-scale-track {position: relative; height: 92px;}
.rp-scale-bar {position: absolute; left: 0; right: 0; top: 14px; height: 16px; border-radius: 8px; background: linear-gradient(90deg, #14a3c7 0%, #8fd0bb 30%, #f5b82e 62%, #ee5a24 100%);}
.rp-scale-range {position: absolute; top: 8px; height: 28px; border: 3px solid #fff; border-radius: 8px;}
.rp-scale-tick {position: absolute; top: 46px; transform: translateX(-50%); text-align: center; font-size: .95rem; line-height: 1.2; white-space: nowrap; color: #fff !important;}
.rp-scale-tick b {display: block; font-size: 1.1rem; color: #fff !important;}
.rp-scale-tick::before {content: ""; position: absolute; left: 50%; top: -12px; height: 10px; width: 2px; background: #fff;}
.rp-scale-end {position: absolute; top: 46px; font-size: .92rem; color: #dfe9ee !important;}

/* formas de uso */
.rp-ways {display: grid; grid-template-columns: minmax(0, 1fr); gap: 0; margin-top: 4px;}
.rp-ways > div {min-width: 0; padding: 18px 0 14px; border-top: 1px solid var(--border-color-primary);}
.rp-ways > div:first-child {border-top: 0; padding-top: 4px;}
.rp-ways h3 {font-family: var(--rp-head) !important; font-weight: 700 !important; font-size: 1.6rem !important; margin: 0 0 6px !important; padding: 0 !important;
    border: 0 !important; color: var(--body-text-color) !important;}
.rp-ways p {margin: 0 0 8px; font-size: 1.06rem; line-height: 1.55;}
.rp-ways pre {margin: 8px 0 8px; padding: 14px 18px; border-radius: 10px; background: #0f1f2b; color: #d7edf3; font-size: .98rem; line-height: 1.6; overflow-x: auto; max-width: 34em; white-space: pre-wrap; overflow-wrap: anywhere;}
.rp-ways pre code {background: transparent !important; color: inherit !important; padding: 0 !important; font-size: inherit !important;}
.rp-ways a {font-weight: 700; color: #0b6f8a !important; text-decoration: underline; text-underline-offset: 3px; padding: 0 !important; margin: 0 !important;}

/* límites */
.rp-limits {margin: 12px 0 0 !important; padding: 0 !important; list-style: none !important; display: grid; gap: 0;}
.rp-limits li {list-style: none !important; padding: 13px 0 13px 22px !important; border-top: 1px solid var(--border-color-primary); position: relative; font-size: 1.1rem; line-height: 1.6; margin: 0;}
.rp-limits li:first-child {border-top: 0;}
.rp-limits li::before {content: ""; position: absolute; left: 0; top: 1.15em; width: 10px; height: 10px; border-radius: 2px; background: #ee8b1f;}
.rp-limits b {font-weight: 700;}
.rp-perf {margin-top: 18px; padding: 16px 20px; border-radius: 12px; background: rgba(20, 163, 199, .12); border-left: 6px solid #14a3c7;}
.rp-perf p {margin: 0; font-size: 1.08rem;}

/* cierre */
.rp-cta {border-radius: 20px; padding: 34px 40px; background: rgba(20, 163, 199, .13); border: 1px solid rgba(20, 163, 199, .5); margin: 10px 0 6px;}
.rp-cta h2 {font-family: var(--rp-head) !important; font-weight: 800 !important; font-size: 2.6rem !important; line-height: 1 !important; margin: 0 0 8px !important;
    color: var(--body-text-color) !important; border: 0 !important; padding: 0 !important;}
.rp-cta p {margin: 0 0 8px; font-size: 1.14rem; line-height: 1.6; max-width: 44em; color: var(--body-text-color);}
.rp-cta a {font-weight: 700; color: #0b6f8a !important; text-decoration: underline; text-underline-offset: 3px; margin: 0 22px 0 0 !important; padding: 0 !important; font-size: 1.08rem;}

.rp-cta-btn, .rp-cta-btn button {font-size: 1.15rem !important; font-weight: 800 !important; padding: 15px 24px !important; min-height: 58px; border: 2px solid #14a3c7 !important;}
.rp-cta-btn.secondary, .rp-cta-btn.secondary button {background: transparent !important; color: var(--body-text-color) !important;}

@media (max-width: 860px) {
  .rp-hero {grid-template-columns: minmax(0, 1fr); padding: 30px 24px 30px; gap: 28px;}
  .rp-ficha {transform: none;}
  .rp-sec {grid-template-columns: minmax(0, 1fr); padding: 32px 2px 30px;}
  .rp-sec h2 {font-size: 2.1rem !important;}
  .rp-qa, .rp-eq, .rp-band {grid-template-columns: minmax(0, 1fr);}
  .rp-id {font-size: 1.55rem;}
  .rp-hero h1 {font-size: 3.4rem !important;}
  .rp-band {padding: 28px 24px;}
  .rp-cta {padding: 26px 22px;}
}
"""


def _scope(css: str) -> str:
    """Prefija cada selector ``.rp-`` de primer nivel con ``.gradio-container`` para ganarle en especificidad a los estilos de Gradio.

    Las reglas dentro de ``@media`` (con sangría) no se tocan: Gradio ya les antepone su propio prefijo.
    """

    def one(m: re.Match) -> str:
        sels = ", ".join(f".gradio-container {s.strip()}" for s in m.group(2).split(","))
        return f"{m.group(1)}{sels} {{"

    return re.sub(r"(?m)^()(\.rp-[^{]+?)\s*\{", one, css)


ROOT_VARS = (
    ".gradio-container {--rp-ink: #0f1f2b; --rp-head: 'Barlow Condensed', 'Arial Narrow', 'Roboto Condensed', Impact, sans-serif; "
    "--rp-stencil: 'Saira Stencil One', 'Barlow Condensed', Impact, sans-serif;}\n"
)
HOME_CSS = ROOT_VARS + _scope(_RAW_CSS)

# ----------------------------------------------------------------------------------------- textos
LEVEL = {"es": {"HIGH": "ALTO", "MEDIUM": "MEDIO", "LOW": "BAJO"}, "en": {"HIGH": "HIGH", "MEDIUM": "MEDIUM", "LOW": "LOW"}}

HOME = {
    "es": {
        "lead": "Anticipa fallas y temperaturas fuera de rango en tus contenedores refrigerados, leyendo los registros que ya "
                "descargas de los equipos Carrier y StarCool.",
        "points": [
            "Avisa con 6, 12 y 24 horas de anticipación",
            "Explica cada aviso con motivos en palabras",
            "Tiene en cuenta el calor de Guayaquil",
        ],
        "gh": "Código en GitHub",
        "nb": "Cuaderno en Colab",
        # ficha de ejemplo
        "f_id": "MRKU|346094 0",
        "f_meta": "Carrier, consigna −18 °C",
        "f_big": "100 %",
        "f_bigtxt": "probabilidad de salir del rango en las próximas 6 horas",
        "f_why": ["Alarmas en las últimas 24 h: 2 (habitual 0)",
                  "Temperatura de control vs consigna, ahora: +5,0 (habitual 0,0)"],
        "f_note": "Ejemplo con datos simulados. Así se ve cada contenedor en el informe.",
        # para qué sirve
        "use_h": "Para qué sirve",
        "use_p": "Es una herramienta de apoyo para decidir qué contenedores revisar primero. Cada contenedor de la flota recibe "
                 "respuestas a cuatro preguntas.",
        "qa": [
            ("¿Cuál reviso primero?", "Cada contenedor recibe un nivel BAJO, MEDIO o ALTO. Ordenas la flota y empiezas por los ALTO."),
            ("¿Se va a salir de rango?", "Probabilidad de que la temperatura de control salga del rango permitido en las próximas 6, 12 y 24 horas."),
            ("¿Va a dar una alarma?", "Probabilidad de que el equipo registre una alarma nueva en esos mismos plazos."),
            ("¿Por qué lo marca?", "Cada aviso trae sus motivos en palabras, por ejemplo «alarmas en las últimas 24 h: 2 (habitual 0)»."),
        ],
        # informe
        "rep_h": "Así se ve el informe",
        "rep_p": "Una fila por contenedor, lista para ordenar por riesgo y descargar en CSV. La anomalía va de 0 a 1 y mide qué tan "
                 "raro es el comportamiento actual comparado con la flota; no es una probabilidad de falla.",
        "rep_cols": ["Contenedor", "Marca", "Nivel", "Sale de rango en 12 h", "Alarma nueva en 12 h", "Anomalía", "Motivos"],
        "rep_rows": [
            ("MRKU3460940", "Carrier", "HIGH", "100 %", "—", "0,96", "alarmas en las últimas 24 h: 2 (habitual 0)"),
            ("MSKU9872669", "StarCool", "MEDIUM", "0 %", "—", "0,96", "alarmas en las últimas 24 h: 1 (habitual 0)"),
            ("CMAU0296290", "StarCool", "LOW", "0 %", "2 %", "0,67", "sin señales inusuales"),
        ],
        "rep_note": "Filas reales de una corrida con datos simulados. El guion (—) en la alarma indica que ya hubo una alarma en ese plazo, "
                    "así que no hay una «nueva» que predecir.",
        # cómo funciona
        "how_h": "Cómo funciona",
        "how_steps": [
            ("Lee tus archivos",
             "Convierte los archivos de Carrier y StarCool en dos tablas comunes: lecturas (consigna, temperaturas, corriente, "
             "presiones) y eventos (alarmas, descongelamientos, pérdidas de energía)."),
            ("Ordena el tiempo",
             "Lleva todo a pasos de una hora. Solo rellena huecos cortos; en los huecos largos no inventa datos."),
            ("Calcula las señales",
             "Usa únicamente información del pasado: el error de la temperatura frente a la consigna, las presiones y la corriente "
             "frente a lo normal de ese contenedor, las alarmas recientes y variables de calor. Una prueba automática verifica que "
             "el modelo nunca «mira al futuro»."),
            ("Se etiqueta solo",
             "No hay que marcar nada a mano. Una excursión es salir de ±2 °C (carga refrigerada) o ±3 °C (carga congelada) durante "
             "al menos dos lecturas seguidas. Se ignoran los descongelamientos y las horas posteriores a una puerta abierta o una "
             "pérdida de energía."),
            ("Predice y explica",
             "Un modelo de árboles con gradiente (HistGradientBoosting) por cada objetivo y plazo, con probabilidades calibradas por "
             "regresión isotónica, y un IsolationForest para la anomalía. Se valida por contenedor: ninguno sirve a la vez para "
             "entrenar y para probar."),
        ],
        "tools_label": "Hecho con",
        "tools": ["Python", "scikit-learn", "HistGradientBoosting", "IsolationForest", "pandas", "Gradio", "Jupyter y Colab", "Hugging Face"],
        # equipos
        "eq_h": "Qué equipos lee",
        "eq_p": "Funciona con los registros de datos que ya guardan los equipos. No hay lectura en tiempo real ni conexión directa: "
                "trabaja sobre los archivos que descargas.",
        "eq_carrier_tag": "Transicold, registrador DataCORDER",
        "eq_carrier": "Guarda temperaturas, consigna, alarmas y eventos del viaje. Se descarga con DataLINE o DataVIEW: abre el "
                      "archivo, genera el informe de datos crudos (Raw Data Report) y guárdalo como texto o CSV. Los archivos .dcx "
                      "hay que exportarlos primero.",
        "eq_star_tag": "Star Cool, software StarView",
        "eq_star": "Con StarView conéctate a la unidad, usa «Retrieve from unit» y guarda el registro como CSV. Trae lecturas a "
                   "intervalo fijo y filas de alarmas y avisos.",
        "eq_note": "Fotos de referencia de los equipos.",
        # calor
        "heat_h": "Pensado para el calor de Guayaquil",
        "heat_p1": "Guayaquil es un puerto muy caliente: el equipo trabaja más y falla más. Por eso el modelo mira la temperatura "
                   "máxima del ambiente en 24 horas, las horas sobre 30 °C y la diferencia entre ambiente y consigna.",
        "heat_p2": "El simulador incluido usa un clima de 21 a 39 °C con ciclo diario. Para tus propios registros, entrena con "
                   "viajes de Guayaquil o de rutas igual de calientes.",
        "scale_cap": "Clima simulado de Guayaquil: 21 a 39 °C",
        "scale_tick": ("30 °C", "cuenta como hora de calor"),
        # formas de uso
        "ways_h": "Tres formas de usarlo",
        "ways": [
            ("En esta web", "Prueba la demo con viajes simulados o sube tus registros (CSV, TXT, TSV, LOG o un ZIP). Descargas el "
                            "informe, la evaluación y el modelo. Tiene selector de español e inglés.", None),
            ("En tu computadora", "Con la línea de comandos o la misma web en local. Es lo recomendable si tus registros son confidenciales.",
             'pip install -e ".[web]"\npython app.py\n\nreefer-predict train --logs registros'),
            ("En un cuaderno", "Jupyter o Google Colab con el flujo completo, los gráficos y la explicación de cada sección.", "nb"),
        ],
        "ways_nb": "Abrir el cuaderno en Colab",
        # límites
        "lim_h": "Lo que hay que saber antes de usarlo",
        "lim": [
            ("Se probó solo con datos simulados.", "Las métricas sirven para comprobar que todo funciona; no prueban que acierte con tus contenedores. "
             "Entrénalo con tus registros y mira primero la tabla de evaluación."),
            ("Los formatos de exportación son una suposición informada.", "Carrier y StarCool no publican la estructura exacta de sus archivos. "
             "Si alguno no se entiende, se corrige con una correspondencia de columnas, sin tocar código."),
            ("Los archivos .dcx de Carrier no se leen directamente.", "Expórtalos desde DataLINE a CSV o texto."),
            ("El catálogo de alarmas de StarCool está sin verificar.", "Contrástalo con el manual oficial de tu modelo."),
            ("Es una herramienta de apoyo para priorizar inspecciones.", "No reemplaza la revisión previa al viaje (PTI) ni el monitoreo del fabricante."),
        ],
        "perf": "<b>Qué tan bien funciona, en simulación.</b> Con 100 viajes simulados de Guayaquil, la predicción de salida de rango a 12 h tuvo "
                "AUC 0,87 y, en el nivel ALTO, precisión de 0,90 con sensibilidad de 0,71. La predicción de alarmas fue más floja "
                "(precisión media de 0,31 a 12 h). Con pocos contenedores con fallas estas cifras cambian mucho de una corrida a otra.",
        # cierre
        "cta_h": "Pruébalo con datos simulados en un par de minutos",
        "cta_p": "No necesitas instalar nada: abre la demo, deja que simule una flota con clima de Guayaquil y mira el ranking de riesgo. "
                 "Cuando tengas tus registros, súbelos en la pestaña «Mis registros».",
    },
    "en": {
        "lead": "Anticipate failures and out-of-range temperatures in your reefer containers by reading the logs you already "
                "download from Carrier and StarCool units.",
        "points": [
            "Warns 6, 12 and 24 hours ahead",
            "Explains every warning in plain words",
            "Accounts for Guayaquil's heat",
        ],
        "gh": "Code on GitHub",
        "nb": "Notebook on Colab",
        "f_id": "MRKU|346094 0",
        "f_meta": "Carrier, setpoint −18 °C",
        "f_big": "100 %",
        "f_bigtxt": "chance of leaving the range in the next 6 hours",
        "f_why": ["Alarms in the last 24 h: 2 (usual 0)",
                  "Control temperature vs setpoint, now: +5.0 (usual 0.0)"],
        "f_note": "Example with simulated data. This is how each container looks in the report.",
        "use_h": "What it is for",
        "use_p": "It is a support tool for deciding which containers to inspect first. Every container in the fleet gets an "
                 "answer to four questions.",
        "qa": [
            ("Which one do I check first?", "Each container gets a LOW, MEDIUM or HIGH level. Sort the fleet and start with the HIGH ones."),
            ("Will it leave the range?", "Chance that the control temperature leaves the allowed range in the next 6, 12 and 24 hours."),
            ("Will it raise an alarm?", "Chance that the unit records a new alarm in those same time windows."),
            ("Why is it flagged?", "Every warning comes with its reasons in plain words, for example “alarms in the last 24 h: 2 (usual 0)”."),
        ],
        "rep_h": "What the report looks like",
        "rep_p": "One row per container, ready to sort by risk and download as CSV. Anomaly runs from 0 to 1 and measures how unusual "
                 "current behaviour is compared with the fleet; it is not a failure probability.",
        "rep_cols": ["Container", "Brand", "Level", "Leaves range in 12 h", "New alarm in 12 h", "Anomaly", "Reasons"],
        "rep_rows": [
            ("MRKU3460940", "Carrier", "HIGH", "100 %", "—", "0.96", "alarms in the last 24 h: 2 (usual 0)"),
            ("MSKU9872669", "StarCool", "MEDIUM", "0 %", "—", "0.96", "alarms in the last 24 h: 1 (usual 0)"),
            ("CMAU0296290", "StarCool", "LOW", "0 %", "2 %", "0.67", "no unusual signals"),
        ],
        "rep_note": "Real rows from a run on simulated data. A dash (—) under alarm means an alarm already happened in that window, "
                    "so there is no “new” one to predict.",
        "how_h": "How it works",
        "how_steps": [
            ("Reads your files",
             "Turns Carrier and StarCool files into two common tables: readings (setpoint, temperatures, current, pressures) and "
             "events (alarms, defrosts, power losses)."),
            ("Lines up the time",
             "Brings everything to one-hour steps. It only fills short gaps; it never invents data in long ones."),
            ("Computes the signals",
             "Uses past information only: temperature error against the setpoint, pressures and current against that container's "
             "own normal, recent alarms and heat variables. An automated test checks that the model never “looks into the future”."),
            ("Labels itself",
             "Nothing has to be marked by hand. An excursion is leaving ±2 °C (chilled cargo) or ±3 °C (frozen cargo) for at least "
             "two readings in a row. Defrosts and the hours after an open door or a power loss are ignored."),
            ("Predicts and explains",
             "A gradient-boosted tree model (HistGradientBoosting) for each target and time window, with probabilities calibrated "
             "by isotonic regression, and an IsolationForest for the anomaly. It is validated by container: no container is used "
             "for both training and testing."),
        ],
        "tools_label": "Built with",
        "tools": ["Python", "scikit-learn", "HistGradientBoosting", "IsolationForest", "pandas", "Gradio", "Jupyter and Colab", "Hugging Face"],
        "eq_h": "Which units it reads",
        "eq_p": "It works with the data logs the units already keep. There is no real-time reading or direct connection: it works on "
                "the files you download.",
        "eq_carrier_tag": "Transicold, DataCORDER recorder",
        "eq_carrier": "Stores temperatures, setpoint, alarms and trip events. Download it with DataLINE or DataVIEW: open the file, "
                      "generate the Raw Data Report and save it as text or CSV. .dcx files have to be exported first.",
        "eq_star_tag": "Star Cool, StarView software",
        "eq_star": "With StarView, connect to the unit, use “Retrieve from unit” and save the log as CSV. It holds readings at a "
                   "fixed interval plus alarm and warning rows.",
        "eq_note": "Reference photos of the equipment.",
        "heat_h": "Built for Guayaquil's heat",
        "heat_p1": "Guayaquil is a very hot port: units work harder and fail more. That is why the model looks at the highest ambient "
                   "temperature in 24 hours, the hours above 30 °C and the gap between ambient and setpoint.",
        "heat_p2": "The built-in simulator uses a 21 to 39 °C climate with a daily cycle. For your own logs, train on Guayaquil trips "
                   "or on routes just as hot.",
        "scale_cap": "Simulated Guayaquil climate: 21 to 39 °C",
        "scale_tick": ("30 °C", "counts as a hot hour"),
        "ways_h": "Three ways to use it",
        "ways": [
            ("On this website", "Try the demo with simulated trips or upload your logs (CSV, TXT, TSV, LOG or a ZIP). You download the "
                                "report, the evaluation and the model. It has a Spanish / English switch.", None),
            ("On your computer", "With the command line or this same web app running locally. Best choice if your logs are confidential.",
             'pip install -e ".[web]"\npython app.py\n\nreefer-predict --lang en train --logs logs'),
            ("In a notebook", "Jupyter or Google Colab with the full workflow, the charts and an explanation of every section.", "nb"),
        ],
        "ways_nb": "Open the notebook in Colab",
        "lim_h": "What to know before using it",
        "lim": [
            ("It has only been tested on simulated data.", "The metrics show that everything works; they do not prove it will be right on "
             "your containers. Train it on your own logs and read the evaluation table first."),
            ("The export formats are an informed assumption.", "Carrier and StarCool do not publish the exact layout of their files. "
             "If one is not understood, fix it with a column mapping, no code changes."),
            ("Carrier .dcx files cannot be read directly.", "Export them from DataLINE to CSV or text."),
            ("The StarCool alarm catalogue is unverified.", "Check it against the official manual for your model."),
            ("It is a support tool for prioritising inspections.", "It does not replace the pre-trip inspection (PTI) or the manufacturer's monitoring."),
        ],
        "perf": "<b>How well it works, in simulation.</b> On 100 simulated Guayaquil trips, predicting an out-of-range temperature 12 h ahead "
                "reached an AUC of 0.87 and, at the HIGH level, a precision of 0.90 with recall of 0.71. Alarm prediction was weaker "
                "(average precision of 0.31 at 12 h). With few failing containers these figures change a lot between runs.",
        "cta_h": "Try it with simulated data in a couple of minutes",
        "cta_p": "There is nothing to install: open the demo, let it simulate a fleet with a Guayaquil climate and look at the risk "
                 "ranking. When you have your own logs, upload them in the “My logs” tab.",
    },
}


# ----------------------------------------------------------------------------------------- piezas
def brandbar_html(lang: str) -> str:
    return f'<div class="rp-bar"><span class="rp-mark">RP</span><b>{NAME}</b></div>'


def hero_html(lang: str) -> str:
    h = HOME[lang]
    points = "".join(f"<li>{escape(p)}</li>" for p in h["points"])
    why = "".join(f"<li>{escape(w)}</li>" for w in h["f_why"])
    return (
        '<section class="rp-hero"><div>'
        f'<h1>{NAME}</h1><p class="rp-lead">{escape(h["lead"])}</p>'
        f'<ul class="rp-points">{points}</ul>'
        f'<div class="rp-links"><a href="{GITHUB_URL}" target="_blank" rel="noopener">{escape(h["gh"])}</a>'
        f'<a href="{NOTEBOOK_URL}" target="_blank" rel="noopener">{escape(h["nb"])}</a></div></div>'
        '<div class="rp-ficha">'
        f'<div class="rp-ficha-top"><span class="rp-id">{escape(h["f_id"]).replace("|", "<br>")}</span>'
        f'<span class="rp-stamp rp-lv-HIGH">{LEVEL[lang]["HIGH"]}</span></div>'
        f'<div class="rp-meta">{escape(h["f_meta"])}</div>'
        f'<div class="rp-big">{escape(h["f_big"])}</div><p class="rp-bigtxt">{escape(h["f_bigtxt"])}</p>'
        f'<ul class="rp-why">{why}</ul><p class="rp-note">{escape(h["f_note"])}</p></div></section>'
    )


def _photo(key: str, icon: str, alt: str) -> str:
    return (
        f'<div class="rp-photo">{icon}<img src="{FOTOS[key]}" alt="{escape(alt)}" loading="lazy" '
        "onerror=\"this.style.display='none'\"></div>"
    )


def home_html(lang: str) -> str:
    h = HOME[lang]
    qa = "".join(f"<div><h3>{escape(q)}</h3><p>{escape(a)}</p></div>" for q, a in h["qa"])

    head = "".join(f"<th{' class=rp-num' if i in (3, 4, 5) else ''}>{escape(c)}</th>" for i, c in enumerate(h["rep_cols"]))
    rows = "".join(
        f'<tr><td class="rp-cid">{cid}</td><td>{brand}</td><td><span class="rp-pill rp-{lv}">{LEVEL[lang][lv]}</span></td>'
        f'<td class="rp-num">{exc}</td><td class="rp-num">{alm}</td><td class="rp-num">{ano}</td><td>{escape(why)}</td></tr>'
        for cid, brand, lv, exc, alm, ano, why in h["rep_rows"]
    )

    steps = "".join(
        f'<li><span class="rp-n">{i}</span><div><h3>{escape(t)}</h3><p>{escape(p)}</p></div></li>'
        for i, (t, p) in enumerate(h["how_steps"], start=1)
    )
    tools = "".join(f"<li>{escape(t)}</li>" for t in h["tools"])

    ways = []
    for title, text, extra in h["ways"]:
        block = f"<h3>{escape(title)}</h3><p>{escape(text)}</p>"
        if extra == "nb":
            block += f'<p><a href="{NOTEBOOK_URL}" target="_blank" rel="noopener">{escape(h["ways_nb"])}</a></p>'
        elif extra:
            block += f"<pre><code>{escape(extra)}</code></pre>"
        ways.append(f"<div>{block}</div>")

    lim = "".join(f"<li><b>{escape(b)}</b> {escape(t)}</li>" for b, t in h["lim"])
    tick_b, tick_s = h["scale_tick"]

    return (
        f'<section class="rp-sec"><h2>{escape(h["use_h"])}</h2><div class="rp-body"><p>{escape(h["use_p"])}</p>'
        f'<div class="rp-qa">{qa}</div></div></section>'
        f'<section class="rp-sec"><h2>{escape(h["rep_h"])}</h2><div class="rp-body"><p>{escape(h["rep_p"])}</p>'
        f'<div class="rp-tablewrap"><table class="rp-table"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
        f'<p class="rp-small" style="margin-top:10px">{escape(h["rep_note"])}</p></div></section>'
        f'<section class="rp-sec"><h2>{escape(h["how_h"])}</h2><div class="rp-body"><ol class="rp-steps">{steps}</ol>'
        f'<p class="rp-toolslabel">{escape(h["tools_label"])}</p><ul class="rp-tools">{tools}</ul></div></section>'
        f'<section class="rp-sec"><h2>{escape(h["eq_h"])}</h2><div class="rp-body"><p>{escape(h["eq_p"])}</p>'
        '<div class="rp-eq">'
        f'<figure>{_photo("carrier", "🧊", "Carrier NaturaLINE")}<figcaption><h3>Carrier</h3>'
        f'<p class="rp-prod">{escape(h["eq_carrier_tag"])}</p><p>{escape(h["eq_carrier"])}</p></figcaption></figure>'
        f'<figure>{_photo("starcool", "❄️", "Star Cool")}<figcaption><h3>StarCool</h3>'
        f'<p class="rp-prod">{escape(h["eq_star_tag"])}</p><p>{escape(h["eq_star"])}</p></figcaption></figure></div>'
        f'<p class="rp-small">{escape(h["eq_note"])}</p></div></section>'
        '<section class="rp-band"><div>'
        f'<h2>{escape(h["heat_h"])}</h2><p>{escape(h["heat_p1"])}</p><p>{escape(h["heat_p2"])}</p></div>'
        f'<div class="rp-scale"><div class="rp-scale-cap">{escape(h["scale_cap"])}</div><div class="rp-scale-track">'
        '<div class="rp-scale-bar"></div>'
        '<div class="rp-scale-range" style="left:24%;width:72%"></div>'
        f'<div class="rp-scale-tick" style="left:60%"><b>{escape(tick_b)}</b>{escape(tick_s)}</div>'
        '<span class="rp-scale-end" style="left:0">15 °C</span>'
        '<span class="rp-scale-end" style="right:0">40 °C</span></div></div></section>'
        f'<section class="rp-sec"><h2>{escape(h["ways_h"])}</h2><div class="rp-body"><div class="rp-ways">{"".join(ways)}</div></div></section>'
        f'<section class="rp-sec"><h2>{escape(h["lim_h"])}</h2><div class="rp-body"><ul class="rp-limits">{lim}</ul>'
        f'<div class="rp-perf"><p>{h["perf"]}</p></div></div></section>'
    )


def cta_html(lang: str) -> str:
    h = HOME[lang]
    return (
        f'<section class="rp-cta"><h2>{escape(h["cta_h"])}</h2><p>{escape(h["cta_p"])}</p>'
        f'<p><a href="{GITHUB_URL}" target="_blank" rel="noopener">{escape(h["gh"])}</a>'
        f'<a href="{NOTEBOOK_URL}" target="_blank" rel="noopener">{escape(h["nb"])}</a></p></section>'
    )
