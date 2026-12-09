"""REEFER - presentación visual de la web (estilos, encabezado con fotos y galería de ejemplos), ES / EN.

Este módulo solo contiene texto, HTML y CSS; la lógica de análisis sigue en ``app.py``.
Las imágenes (fotos de los equipos y gráficos del cuaderno) se leen del repositorio de GitHub, de modo que el
Space no tiene que guardar archivos binarios; si no se pueden cargar, la página sigue funcionando con texto.
"""
from __future__ import annotations

import os
from html import escape

GITHUB_URL = "https://github.com/eduardoceballos666/REEFER_SOFTWARE"
RAW = os.environ.get("REEFER_ASSET_BASE", "https://raw.githubusercontent.com/eduardoceballos666/REEFER_SOFTWARE/main/docs")
NOTEBOOK_URL = (
    "https://colab.research.google.com/github/eduardoceballos666/REEFER_SOFTWARE/blob/main/"
    "notebooks/prediccion_de_fallas_reefers_colab.ipynb"
)

FOTOS = {
    "carrier": f"{RAW}/img/carrier_naturaline.jpg",
    "starcool": f"{RAW}/img/starcool_unidades.jpg",
}

# ----------------------------------------------------------------------------------------- estilos
CSS = """
.gradio-container {max-width: 1180px !important; margin: auto; font-size: 17px;}
.gradio-container .prose, .gradio-container .prose p, .gradio-container .prose li {font-size: 1.06rem; line-height: 1.7;}
.gradio-container .prose h3 {font-size: 1.55rem; font-weight: 800; margin: 1.5em 0 .5em; padding-left: 14px;
    border-left: 7px solid #0ea5e9; letter-spacing: -.01em;}
.gradio-container .prose h1 {font-weight: 900;}
.gradio-container label span, .gradio-container .block-info {font-size: 1rem !important;}
button[role="tab"] {font-size: 1.12rem !important; font-weight: 700 !important; padding: 12px 18px !important;}
button.primary {font-size: 1.15rem !important; font-weight: 800 !important; padding: 14px 24px !important;}
#lang-box {max-width: 270px; margin-left: auto;}
#footer {text-align: center; font-size: 1rem; padding: 18px 0;}
.aviso, .aviso .prose {background: transparent !important; border: 0 !important; padding: 0 !important; box-shadow: none !important;}
.aviso p {margin: 0 !important; font-size: 1.08rem; border-left: 6px solid #f59e0b; background: rgba(245, 158, 11, .15);
    padding: 13px 20px; border-radius: 10px;}

/* ---- encabezado */
.rf-hero {background: linear-gradient(120deg, #0b3a6f 0%, #0e6ba8 55%, #14b8a6 100%); color: #fff; border-radius: 22px;
    padding: 34px 36px 30px; box-shadow: 0 10px 30px rgba(11, 58, 111, .35); position: relative; overflow: hidden;}
.rf-hero::after {content: "❄"; position: absolute; right: 26px; top: -18px; font-size: 190px; opacity: .13;}
.rf-kicker {font-size: 1rem; letter-spacing: .14em; text-transform: uppercase; font-weight: 800; color: #e0f2fe;}
.rf-hero h1 {font-size: 4.2rem; line-height: 1; margin: 6px 0 10px; font-weight: 900; color: #fff; letter-spacing: .03em;}
.rf-sub {font-size: 1.5rem; line-height: 1.4; font-weight: 600; max-width: 820px; margin: 0 0 18px; color: #fff;}
.rf-chips {display: flex; flex-wrap: wrap; gap: 10px;}
.rf-chips span {background: rgba(255,255,255,.18); border: 1px solid rgba(255,255,255,.45); padding: 7px 15px;
    border-radius: 999px; font-size: 1.02rem; font-weight: 700; color: #fff;}
.rf-brands {display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px; margin: 20px 0;}
.rf-brand {margin: 0; border: 1px solid var(--border-color-primary); border-radius: 18px; overflow: hidden;
    background: var(--background-fill-secondary); box-shadow: 0 4px 16px rgba(0,0,0,.10);}
.rf-photo {height: 300px; background: linear-gradient(135deg, #cfe6f5, #eaf6fb); display: flex; align-items: center;
    justify-content: center; font-size: 4rem;}
.rf-photo img {width: 100%; height: 100%; object-fit: cover; display: block;}
.rf-brand figcaption {padding: 16px 20px 18px;}
.rf-brand h3 {margin: 0 0 4px; font-size: 1.6rem; font-weight: 900; color: var(--body-text-color); border: 0; padding: 0;}
.rf-brand .rf-tag {display: inline-block; font-size: .95rem; font-weight: 800; color: #0369a1; margin-bottom: 8px;}
.rf-brand p {margin: 0; font-size: 1.08rem; line-height: 1.6; color: var(--body-text-color);}
.rf-brand small {display: block; margin-top: 10px; opacity: .75; font-size: .88rem;}
.rf-steps {display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin: 6px 0 14px;}
.rf-step {border-radius: 16px; padding: 18px 20px; background: var(--background-fill-secondary);
    border: 1px solid var(--border-color-primary); border-top: 6px solid #0ea5e9;}
.rf-step:nth-child(2) {border-top-color: #14b8a6;}
.rf-step:nth-child(3) {border-top-color: #f97316;}
.rf-step .n {font-size: 2.1rem;}
.rf-step b {display: block; font-size: 1.28rem; margin: 2px 0 4px; color: var(--body-text-color);}
.rf-step span {font-size: 1.04rem; line-height: 1.55; color: var(--body-text-color);}

/* ---- galería */
.rf-intro {font-size: 1.15rem; line-height: 1.65; margin: 4px 0 18px; color: var(--body-text-color);}
.rf-gal {display: grid; gap: 26px;}
.rf-card {border: 1px solid var(--border-color-primary); border-radius: 18px; overflow: hidden;
    background: var(--background-fill-secondary); box-shadow: 0 4px 16px rgba(0,0,0,.10);}
.rf-card .rf-img {background: #fff; text-align: center; border-bottom: 1px solid var(--border-color-primary);}
.rf-card .rf-img img {max-width: 100%; height: auto; display: block; margin: 0 auto;}
.rf-card .rf-body {padding: 20px 26px 24px;}
.rf-card h3 {margin: 0 0 10px; font-size: 1.55rem; font-weight: 900; border: 0; padding: 0; color: var(--body-text-color);}
.rf-card .rf-num {display: inline-block; background: #0ea5e9; color: #fff; border-radius: 10px; padding: 2px 12px;
    margin-right: 10px; font-size: 1.2rem;}
.rf-card .rf-k {font-weight: 900; color: #0369a1; font-size: 1.02rem; text-transform: uppercase; letter-spacing: .06em;
    margin: 14px 0 3px;}
.rf-card p {margin: 0; font-size: 1.12rem; line-height: 1.65; color: var(--body-text-color);}
.rf-card .rf-ex {margin-top: 14px; padding: 12px 16px; border-radius: 12px; background: rgba(14, 165, 233, .12);
    font-size: 1.08rem; line-height: 1.6; color: var(--body-text-color);}
.rf-card a.rf-open {display: inline-block; margin-top: 12px; font-weight: 700; color: #0369a1;}
@media (max-width: 760px) {
  .rf-brands, .rf-steps {grid-template-columns: 1fr;}
  .rf-hero h1 {font-size: 3rem;}
  .rf-sub {font-size: 1.2rem;}
  .rf-photo {height: 220px;}
}
"""

# ----------------------------------------------------------------------------------------- textos
H = {
    "es": {
        "kicker": "Contenedores refrigerados · Guayaquil, Ecuador",
        "title": "REEFER",
        "sub": "Anticipa fallas y temperaturas fuera de rango en cada contenedor, leyendo sus registros de datos.",
        "chips": ["🧊 Carrier · DataCORDER", "❄️ StarCool · StarView", "🌡️ Con el calor de Guayaquil",
                  "⏱️ Avisa 6, 12 y 24 horas antes"],
        "carrier_name": "Carrier",
        "carrier_tag": "Transicold · DataCORDER",
        "carrier_txt": "Guarda temperaturas, consigna, alarmas y eventos del viaje. Se descarga con el equipo de lectura "
                       "o con DataLINE / DataVIEW y se exporta a CSV o texto para este programa.",
        "star_name": "StarCool",
        "star_tag": "Star Cool · StarView",
        "star_txt": "Su registro se recupera de la unidad con el software StarView y se guarda como CSV. Este programa "
                    "lee ese archivo igual que el de Carrier.",
        "photo_note": "Fotos de referencia de los equipos.",
        "s1_t": "Lee los registros", "s1": "Entiende archivos de Carrier y StarCool, con fecha, consigna, temperaturas y alarmas.",
        "s2_t": "Aprende de la flota", "s2": "Compara cada contenedor con su propia historia y con el calor del puerto.",
        "s3_t": "Avisa a tiempo", "s3": "Marca nivel BAJO, MEDIO o ALTO y dice por qué, para decidir qué revisar primero.",
        "gal_title": "Ejemplos reales del cuaderno",
        "gal_intro": "Estos son los gráficos que produce el cuaderno de Python al analizar una flota simulada de 80 viajes con "
                     "clima de Guayaquil. Cada uno trae su explicación. Con tus propios registros obtienes los mismos "
                     "gráficos en la pestaña «Mis registros».",
        "what": "Qué muestra", "read": "Cómo leerlo", "example": "En este ejemplo", "open": "Abrir imagen completa ↗",
        "nb_link": "Abrir el cuaderno completo en Colab",
        "footer_links": "Código y cuaderno",
    },
    "en": {
        "kicker": "Reefer containers · Guayaquil, Ecuador",
        "title": "REEFER",
        "sub": "Anticipate failures and out-of-range temperatures in every container by reading its data logs.",
        "chips": ["🧊 Carrier · DataCORDER", "❄️ StarCool · StarView", "🌡️ Built for Guayaquil's heat",
                  "⏱️ Warns 6, 12 and 24 hours ahead"],
        "carrier_name": "Carrier",
        "carrier_tag": "Transicold · DataCORDER",
        "carrier_txt": "Stores temperatures, setpoint, alarms and trip events. It is downloaded with the reader device or "
                       "with DataLINE / DataVIEW and exported to CSV or text for this program.",
        "star_name": "StarCool",
        "star_tag": "Star Cool · StarView",
        "star_txt": "Its log is retrieved from the unit with the StarView software and saved as CSV. This program reads "
                    "that file the same way as the Carrier one.",
        "photo_note": "Reference photos of the equipment.",
        "s1_t": "Reads the logs", "s1": "Understands Carrier and StarCool files: date, setpoint, temperatures and alarms.",
        "s2_t": "Learns from the fleet", "s2": "Compares each container with its own history and with the port's heat.",
        "s3_t": "Warns in time", "s3": "Marks LOW, MEDIUM or HIGH level and says why, so you know what to check first.",
        "gal_title": "Real examples from the notebook",
        "gal_intro": "These are the charts the Python notebook produces when it analyses a simulated fleet of 80 trips with a "
                     "Guayaquil climate. Each one comes with its explanation. With your own logs you get the same charts "
                     "in the “My logs” tab.",
        "what": "What it shows", "read": "How to read it", "example": "In this example", "open": "Open full image ↗",
        "nb_link": "Open the full notebook in Colab",
        "footer_links": "Code and notebook",
    },
}


def hero_html(lang: str) -> str:
    h = H[lang]
    chips = "".join(f"<span>{escape(c)}</span>" for c in h["chips"])

    def brand(key: str, icon: str, name: str, tag: str, txt: str) -> str:
        return (
            f'<figure class="rf-brand"><div class="rf-photo">{icon}'
            f'<img src="{FOTOS[key]}" alt="{escape(name)}" loading="lazy" '
            f'style="position:absolute;inset:0;" onerror="this.style.display=\'none\'"></div>'
            f'<figcaption><h3>{escape(name)}</h3><span class="rf-tag">{escape(tag)}</span>'
            f"<p>{escape(txt)}</p><small>{escape(h['photo_note'])}</small></figcaption></figure>"
        )

    brands = (
        brand("carrier", "🧊", h["carrier_name"], h["carrier_tag"], h["carrier_txt"])
        + brand("starcool", "❄️", h["star_name"], h["star_tag"], h["star_txt"])
    )
    # la foto se coloca encima del icono de reserva: el contenedor necesita posición relativa
    brands = brands.replace('class="rf-photo"', 'class="rf-photo" style="position:relative;"')
    steps = "".join(
        f'<div class="rf-step"><div class="n">{n}</div><b>{escape(h[k + "_t"])}</b><span>{escape(h[k])}</span></div>'
        for n, k in (("1️⃣", "s1"), ("2️⃣", "s2"), ("3️⃣", "s3"))
    )
    return (
        f'<div class="rf-hero"><div class="rf-kicker">{escape(h["kicker"])}</div><h1>{escape(h["title"])}</h1>'
        f'<p class="rf-sub">{escape(h["sub"])}</p><div class="rf-chips">{chips}</div></div>'
        f'<div class="rf-brands">{brands}</div><div class="rf-steps">{steps}</div>'
    )


# ----------------------------------------------------------------------------------- galería
# Cada gráfico: archivo en docs/ejemplos/ y su explicación (qué muestra, cómo leerlo, qué pasó en este ejemplo).
from web_gallery import GALERIA  # noqa: E402


def gallery_html(lang: str) -> str:
    h = H[lang]
    cards = []
    for i, g in enumerate(GALERIA, start=1):
        url = f"{RAW}/ejemplos/{g['file']}"
        cards.append(
            f'<div class="rf-card"><div class="rf-img"><a href="{url}" target="_blank" rel="noopener">'
            f'<img src="{url}" alt="{escape(g[lang]["title"])}" loading="lazy"></a></div>'
            f'<div class="rf-body"><h3><span class="rf-num">{i}</span>{escape(g[lang]["title"])}</h3>'
            f'<div class="rf-k">{escape(h["what"])}</div><p>{g[lang]["what"]}</p>'
            f'<div class="rf-k">{escape(h["read"])}</div><p>{g[lang]["read"]}</p>'
            f'<div class="rf-ex"><b>{escape(h["example"])}:</b> {g[lang]["example"]}</div>'
            f'<a class="rf-open" href="{url}" target="_blank" rel="noopener">{escape(h["open"])}</a></div></div>'
        )
    return (
        f'<p class="rf-intro">{escape(h["gal_intro"])} '
        f'<a href="{NOTEBOOK_URL}" target="_blank" rel="noopener"><b>{escape(h["nb_link"])}</b></a></p>'
        f'<div class="rf-gal">{"".join(cards)}</div>'
    )
