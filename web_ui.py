"""Reefer Predictor - estilos base y galería de ejemplos de la web, ES / EN.

La página de inicio (collage, modelos, cómo funciona) está en ``web_home.py``; la lógica de análisis, en ``app.py``.
Este módulo solo contiene texto, HTML y CSS. Las imágenes (fotos de los equipos y gráficos del cuaderno) se leen del
repositorio de GitHub, de modo que el Space no tiene que guardar archivos binarios; si no se pueden cargar, la página
sigue funcionando con texto. Ninguna parte de la interfaz enlaza a archivos del repositorio.
"""
from __future__ import annotations

import os
from html import escape

RAW = os.environ.get("REEFER_ASSET_BASE", "https://raw.githubusercontent.com/eduardoceballos666/REEFER_SOFTWARE/main/docs")

FOTOS = {
    "carrier": f"{RAW}/img/carrier_naturaline.jpg",
    "starcool": f"{RAW}/img/starcool_unidades.jpg",
}

# ----------------------------------------------------------------------------------------- estilos
CSS = """
.gradio-container {max-width: 1180px !important; width: 100% !important; min-width: 0 !important; margin: 0 auto; font-size: 17px;}
.gradio-container .prose, .gradio-container .prose p, .gradio-container .prose li {font-size: 1.06rem; line-height: 1.7;}
.gradio-container .prose h3 {font-family: var(--rp-head); font-size: 1.95rem; font-weight: 800; margin: 1.4em 0 .5em; padding-left: 14px;
    border-left: 7px solid #14a3c7; line-height: 1.05;}
.gradio-container label span, .gradio-container .block-info {font-size: 1rem !important;}
button[role="tab"] {font-size: 1.12rem !important; font-weight: 700 !important; padding: 12px 18px !important;}
button.primary {font-size: 1.15rem !important; font-weight: 800 !important; padding: 14px 24px !important;}
#lang-box {max-width: 330px; margin-left: auto;}
#lang-box .wrap {display: flex !important; flex-direction: row !important; flex-wrap: nowrap !important; gap: 8px;}
#footer {text-align: center; font-size: 1rem; padding: 18px 0;}
.aviso, .aviso .prose {background: transparent !important; border: 0 !important; padding: 0 !important; box-shadow: none !important;}
.aviso p {margin: 0 !important; font-size: 1.08rem; border-left: 6px solid #ee8b1f; background: rgba(238, 139, 31, .15);
    padding: 13px 20px; border-radius: 10px;}

/* ---- galería de ejemplos */
.rf-intro {font-size: 1.15rem; line-height: 1.65; margin: 4px 0 18px; color: var(--body-text-color);}
.rf-gal {display: grid; gap: 26px;}
.rf-card {border: 1px solid var(--border-color-primary); border-radius: 18px; overflow: hidden;
    background: var(--background-fill-secondary); box-shadow: 0 4px 16px rgba(0,0,0,.10);}
.rf-card .rf-img {background: #fff; text-align: center; border-bottom: 1px solid var(--border-color-primary);}
.rf-card .rf-img img {max-width: 100%; height: auto; display: block; margin: 0 auto;}
.rf-card .rf-body {padding: 20px 26px 24px;}
.rf-card h3 {margin: 0 0 10px; font-family: var(--rp-head); font-size: 1.9rem; font-weight: 800; border: 0; padding: 0; color: var(--body-text-color);}
.rf-card .rf-num {display: inline-block; background: #0f1f2b; color: #fff; border-radius: 8px; padding: 2px 12px 0;
    margin-right: 10px; font-size: 1.5rem;}
.rf-card .rf-k {font-weight: 800; color: #0b6f8a; font-size: 1.12rem; margin: 14px 0 3px;}
.rf-card p {margin: 0; font-size: 1.12rem; line-height: 1.65; color: var(--body-text-color);}
.rf-card .rf-ex {margin-top: 14px; padding: 12px 16px; border-radius: 12px; background: rgba(20, 163, 199, .13);
    border-left: 5px solid #14a3c7; font-size: 1.08rem; line-height: 1.6; color: var(--body-text-color);}
"""

# ----------------------------------------------------------------------------------------- textos
H = {
    "es": {
        "gal_title": "Ejemplos reales del cuaderno",
        "gal_intro": "Estos son los gráficos que produce el software al analizar una flota simulada de 80 viajes con clima de "
                     "Guayaquil. Cada uno trae su explicación. Con registros reales produce los mismos gráficos.",
        "what": "Qué muestra", "read": "Cómo leerlo", "example": "En este ejemplo",
    },
    "en": {
        "gal_title": "Real examples from the notebook",
        "gal_intro": "These are the charts the software produces when it analyses a simulated fleet of 80 trips with a Guayaquil "
                     "climate. Each one comes with its explanation. With real logs it produces the same charts.",
        "what": "What it shows", "read": "How to read it", "example": "In this example",
    },
}


# ----------------------------------------------------------------------------------- galería
# Cada gráfico: archivo en docs/ejemplos/ y su explicación (qué muestra, cómo leerlo, qué pasó en este ejemplo).
from web_gallery import GALERIA  # noqa: E402


def gallery_html(lang: str) -> str:
    h = H[lang]
    cards = []
    for i, g in enumerate(GALERIA, start=1):
        url = f"{RAW}/ejemplos/{g['file']}"
        cards.append(
            f'<div class="rf-card"><div class="rf-img">'
            f'<img src="{url}" alt="{escape(g[lang]["title"])}" loading="lazy"></div>'
            f'<div class="rf-body"><h3><span class="rf-num">{i}</span>{escape(g[lang]["title"])}</h3>'
            f'<div class="rf-k">{escape(h["what"])}</div><p>{g[lang]["what"]}</p>'
            f'<div class="rf-k">{escape(h["read"])}</div><p>{g[lang]["read"]}</p>'
            f'<div class="rf-ex"><b>{escape(h["example"])}:</b> {g[lang]["example"]}</div></div></div>'
        )
    return (
        f'<p class="rf-intro">{escape(h["gal_intro"])}</p>'
        f'<div class="rf-gal">{"".join(cards)}</div>'
    )
