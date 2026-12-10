"""Reefer Predictor - página de inicio de la web: presenta el software y explica cómo trabaja con los datos (ES / EN).

Solo contiene texto, HTML y CSS. Todo lo que se muestra sale de una corrida real del software con 80 viajes simulados
(clima de Guayaquil, semilla 11): la ficha, las tablas, las cifras de desempeño y los gráficos. Son datos simulados.
Las fotos y los gráficos se cargan del repositorio (ver ``web_ui.RAW``); la página no enlaza a ningún archivo.
"""
from __future__ import annotations

import re
from html import escape

from web_ui import FOTOS, RAW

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

/* ---- collage de fotos + título */
.rp-top {display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); grid-template-rows: minmax(236px, auto) minmax(236px, auto); gap: 6px;
    border-radius: 20px; overflow: hidden; background: #0f1f2b; box-shadow: 0 12px 34px rgba(15, 31, 43, .35);}
.rp-tile {position: relative; overflow: hidden; margin: 0 !important; background: #16323f; min-width: 0; min-height: 0;}
.rp-tile img {position: absolute; inset: 0; width: 100%; height: 100%; max-width: none; object-fit: cover; display: block; margin: 0;
    object-position: var(--x, 50%) var(--y, 50%); transform: scale(var(--z, 1)); transform-origin: var(--x, 50%) var(--y, 50%);}
.rp-tile::after {content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 64px; background: linear-gradient(0deg, rgba(15, 31, 43, .78), transparent);}
.rp-tile figcaption {position: absolute; left: 14px; bottom: 11px; z-index: 2; color: #fff !important; font-family: var(--rp-head); font-weight: 700; font-size: 1.15rem;
    letter-spacing: .02em; line-height: 1.1; margin: 0 !important; padding: 0 !important;}
.rp-t1 {grid-column: 1 / span 3; grid-row: 1 / span 2;}
.rp-t2 {grid-column: 4 / span 4; grid-row: 1;}
.rp-t3 {grid-column: 4 / span 2; grid-row: 2;}
.rp-t4 {grid-column: 6 / span 2; grid-row: 2;}
.rp-title {grid-column: 8 / span 5; grid-row: 1 / span 2; color: #fff; padding: 34px 38px 30px; display: flex; flex-direction: column; justify-content: center; min-width: 0;
    background: repeating-linear-gradient(90deg, rgba(255,255,255,.055) 0 3px, transparent 3px 28px),
                linear-gradient(135deg, #0f1f2b 0%, #15303e 62%, #0e4a5b 100%);}
.rp-title h1 {font-family: var(--rp-head) !important; font-weight: 800 !important; font-size: clamp(3.4rem, 6.4vw, 5.8rem) !important;
    line-height: .88 !important; margin: 0 0 18px !important; color: #fff !important; letter-spacing: -.005em; border: 0 !important; padding: 0 !important; text-wrap: balance;}
.rp-lead {font-size: 1.2rem !important; line-height: 1.5 !important; max-width: 31em; color: #e6f4f7 !important; margin: 0 0 16px !important;}
.rp-points {list-style: none !important; padding: 0 !important; margin: 0 !important; display: grid; gap: 7px;}
.rp-points li {display: flex; gap: 12px; align-items: baseline; margin: 0 !important; padding: 0 !important; list-style: none !important;
    color: #d6eaf0 !important; font-size: 1.08rem !important; line-height: 1.4 !important;}
.rp-points li::before {content: ""; flex: none; width: 10px; height: 10px; border-radius: 2px; background: #14a3c7; transform: translateY(1px);}

/* ficha de inspección */
.rp-ficha {background: #f3f8f9; color: #0f1f2b; border-radius: 10px; padding: 22px 24px 18px; transform: rotate(1.4deg);
    box-shadow: 0 16px 36px rgba(0, 0, 0, .30); border-left: 10px solid #14a3c7; position: relative;}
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

/* ---- de los registros a una lista de prioridades */
.rp-flowsec {padding: 38px 2px 12px;}
.rp-flowsec h2, .rp-sec h2 {font-family: var(--rp-head) !important; font-weight: 800 !important; font-size: 2.5rem !important; line-height: 1 !important;
    margin: 0 !important; color: var(--body-text-color) !important; border: 0 !important; padding: 0 !important;}
.rp-flow {display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 0; margin-top: 20px;}
.rp-flow > div {position: relative; min-width: 0; padding: 18px 30px 20px 22px; background: var(--background-fill-secondary);
    border: 1px solid var(--border-color-primary); border-top: 7px solid var(--c, #14a3c7); margin-left: -1px;}
.rp-flow > div:first-child {margin-left: 0; border-radius: 14px 0 0 14px;}
.rp-flow > div:last-child {border-radius: 0 14px 14px 0;}
.rp-flow > div:not(:last-child)::after {content: ""; position: absolute; right: -14px; top: 46%; width: 26px; height: 26px; z-index: 2;
    background: var(--background-fill-secondary); border-top: 1px solid var(--border-color-primary); border-right: 1px solid var(--border-color-primary);
    transform: translateY(-50%) rotate(45deg);}
.rp-flow h3 {font-family: var(--rp-head) !important; font-weight: 800 !important; font-size: 1.6rem !important; line-height: 1.05 !important; margin: 0 0 6px !important;
    padding: 0 !important; border: 0 !important; color: var(--body-text-color) !important;}
.rp-flow p {margin: 0; font-size: 1.04rem; line-height: 1.5; color: var(--body-text-color);}

/* ---- secciones */
.rp-sec {display: grid; grid-template-columns: minmax(0, .8fr) minmax(0, 2.2fr); gap: 12px 40px; padding: 44px 4px 40px;
    border-top: 1px solid var(--border-color-primary);}
.rp-sec.rp-wide {grid-template-columns: minmax(0, 1fr);}
.rp-body {min-width: 0;}
.rp-body p {font-size: 1.14rem; line-height: 1.65; max-width: 46em; margin: 0 0 12px; color: var(--body-text-color);}
.rp-wide .rp-body p {max-width: 58em;}
.rp-body p.rp-small {font-size: .98rem; opacity: .85;}
.rp-body p.rp-subh {font-family: var(--rp-head); font-weight: 800; font-size: 1.7rem; line-height: 1.05; margin: 26px 0 6px; max-width: none;}
.rp-qa {display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 26px 34px; margin-top: 18px;}
.rp-qa h3, .rp-brand h3, .rp-viz h3, .rp-mc h3 {font-family: var(--rp-head) !important; font-weight: 700 !important; line-height: 1.05 !important;
    margin: 0 0 6px !important; padding: 0 !important; border: 0 !important; color: var(--body-text-color) !important;}
.rp-qa h3 {font-size: 1.75rem !important;}
.rp-qa p {margin: 0; font-size: 1.1rem; line-height: 1.55;}

/* datos que recibe */
.rp-brands {display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; margin: 16px 0 8px;}
.rp-brand {min-width: 0; border: 1px solid var(--border-color-primary); border-left: 8px solid var(--c, #14a3c7); border-radius: 14px; padding: 16px 20px 16px;
    background: var(--background-fill-secondary);}
.rp-brand h3 {font-size: 1.8rem !important; font-weight: 800 !important;}
.rp-brand .rp-prod {font-weight: 700; color: #0b6f8a; font-size: 1.02rem; margin: 0 0 8px;}
.rp-brand p {font-size: 1.05rem; line-height: 1.55; margin: 0 0 10px;}
.rp-chips {display: flex; flex-wrap: wrap; gap: 6px; margin: 0 !important; padding: 0 !important; list-style: none !important;}
.rp-chips li {margin: 0 !important; list-style: none !important; padding: 3px 10px; border-radius: 999px; border: 1px solid var(--border-color-primary); font-weight: 600;
    font-size: .9rem; background: var(--background-primary); color: var(--body-text-color);}
.rp-legend {display: flex; flex-wrap: wrap; gap: 8px 22px; margin: 6px 0 0 !important; padding: 0 !important; list-style: none !important; font-size: 1rem;}
.rp-legend li {display: flex; align-items: center; gap: 8px; margin: 0 !important; list-style: none !important; color: var(--body-text-color);}
.rp-legend li::before {content: ""; width: 14px; height: 14px; border-radius: 3px; background: var(--c);}
.rp-events {margin: 6px 0 0 !important; padding: 0 !important; list-style: none !important; display: grid; gap: 4px;}
.rp-events li {display: flex; gap: 14px; margin: 0 !important; list-style: none !important; font-size: 1.05rem; color: var(--body-text-color);}
.rp-events b {font-family: var(--rp-stencil); font-weight: 400; letter-spacing: .03em; min-width: 3.6em;}

/* tablas */
.rp-tablewrap {overflow-x: auto; margin-top: 12px; border: 1px solid var(--border-color-primary); border-radius: 12px;}
.rp-table {display: table !important; table-layout: auto !important; border-collapse: collapse !important; width: 100% !important; min-width: 560px;
    font-size: 1rem; margin: 0 !important; border: 0 !important;}
.rp-table th {text-align: left; font-weight: 700; padding: 11px 10px !important; background: rgba(20, 163, 199, .13); color: var(--body-text-color);
    border: 0 !important; border-bottom: 2px solid #14a3c7 !important; font-size: .95rem; line-height: 1.25; vertical-align: bottom;}
.rp-table td {padding: 12px 10px !important; border: 0 !important; border-top: 1px solid var(--border-color-primary) !important; vertical-align: middle;
    color: var(--body-text-color); height: auto !important; word-break: normal !important; overflow-wrap: normal !important;}
.rp-table tbody tr:first-child td {border-top: 0 !important;}
.rp-table .rp-cid {font-family: var(--rp-stencil); letter-spacing: .03em; font-size: 1rem; white-space: nowrap;}
.rp-table .rp-num {text-align: right; white-space: nowrap; font-variant-numeric: tabular-nums;}
.rp-table th.rp-num {text-align: right;}
.rp-table th.rp-calc {background: rgba(238, 139, 31, .2); border-bottom-color: #ee8b1f !important;}
.rp-table th.rp-pred {background: rgba(31, 122, 82, .2); border-bottom-color: #1f7a52 !important;}
.rp-table th.rp-future {background: transparent; border-bottom: 2px dashed #8aa0ab !important; font-style: italic;}
.rp-table td.rp-future {color: #7b8d97; font-style: italic; text-align: center;}
.rp-table td.rp-bad {color: #c93a28; font-weight: 700;}
.rp-table td.rp-warn {color: #b86a0a; font-weight: 700;}
.rp-table td.rp-last {min-width: 190px; line-height: 1.4;}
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

/* modelos */
.rp-ml {display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin: 12px 0 10px;}
.rp-ml.rp-four {grid-template-columns: repeat(4, minmax(0, 1fr));}
.rp-mc {min-width: 0; border-radius: 14px; padding: 16px 20px 18px; border: 1px solid var(--border-color-primary); border-top: 7px solid #14a3c7;
    background: var(--background-fill-secondary);}
.rp-mc h3 {font-size: 1.55rem !important; font-weight: 800 !important;}
.rp-mc p {margin: 0; font-size: 1.04rem; line-height: 1.55;}
.rp-mc p.rp-when {margin-top: 8px; font-size: .98rem; opacity: .85;}
.rp-badge {display: inline-block; font-weight: 700; font-size: .85rem; padding: 2px 10px; border-radius: 999px; margin-bottom: 8px; background: rgba(20, 163, 199, .18); color: #0b6f8a;}
.rp-mc.rp-opt {border-style: dashed; border-top-style: solid; border-top-color: #ee8b1f; background: transparent;}
.rp-mc.rp-opt .rp-badge {background: rgba(238, 139, 31, .22); color: #9a5a05;}
.rp-tools {display: flex; flex-wrap: wrap; gap: 8px; margin: 6px 0 0 !important; padding: 0 !important; list-style: none !important;}
.rp-tools li {margin: 0 !important; list-style: none !important; padding: 5px 13px; border-radius: 999px; border: 1px solid var(--border-color-primary); font-weight: 600; font-size: 1rem;
    background: var(--background-fill-secondary); color: var(--body-text-color);}
.rp-toolslabel {font-weight: 700; font-size: 1.05rem; margin: 18px 0 2px !important;}

/* lo que entrega */
.rp-out {display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, .9fr); gap: 34px; align-items: start; padding-top: 10px; margin-bottom: 8px;}
.rp-out ul {margin: 0 0 12px !important; padding: 0 !important; list-style: none !important; display: grid; gap: 8px;}
.rp-out li {margin: 0 !important; padding: 0 0 0 22px !important; position: relative; list-style: none !important; font-size: 1.1rem; line-height: 1.55; color: var(--body-text-color);}
.rp-out li::before {content: ""; position: absolute; left: 0; top: .6em; width: 10px; height: 10px; border-radius: 2px; background: #14a3c7;}

/* gráficos */
.rp-viz {padding: 28px 0 26px; border-top: 1px solid var(--border-color-primary);}
.rp-viz:first-of-type {border-top: 0; padding-top: 8px;}
.rp-viz h3 {font-size: 2rem !important; font-weight: 800 !important; margin: 0 0 12px !important;}
.rp-shot {background: #fff; border: 1px solid var(--border-color-primary); border-radius: 14px; overflow: hidden; margin: 0 0 18px;}
.rp-shot img {display: block; width: 100%; height: auto; max-width: 100%; margin: 0;}
.rp-vz {display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px;}
.rp-vz > div {min-width: 0;}
.rp-vz .rp-k {display: block; color: #0b6f8a; font-weight: 800; font-size: 1.1rem; margin-bottom: 4px;}
.rp-vz p {margin: 0; font-size: 1.06rem; line-height: 1.6;}
.rp-vz .rp-eg {padding: 12px 16px; border-radius: 12px; background: rgba(20, 163, 199, .13); border-left: 5px solid #14a3c7;}

/* cómo se extraen los registros */
.rp-ex {display: grid; grid-template-columns: minmax(0, 250px) minmax(0, 250px) minmax(0, 1fr); gap: 20px 28px; align-items: start; margin-top: 16px;}
.rp-ex figure {margin: 0 !important; padding: 0 !important; min-width: 0;}
.rp-ex img {display: block; width: 100%; height: auto; max-width: 100%; margin: 0; border-radius: 14px; border: 1px solid var(--border-color-primary); background: #16323f;}
.rp-ex figcaption {margin: 8px 0 0 !important; padding: 0 !important; font-size: .98rem !important; line-height: 1.45 !important; color: var(--body-text-color) !important;}
.rp-ex-txt {min-width: 0;}
.rp-ex-txt .rp-steps {margin-top: 0;}
.rp-devs {display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; margin-top: 8px; align-items: start;}
.rp-dev {min-width: 0; padding: 14px 18px 16px; border-radius: 12px; background: rgba(238, 139, 31, .13); border-left: 6px solid #ee8b1f;}
.rp-dev p.rp-dev-note {padding: 8px 12px; border-radius: 8px; background: rgba(201, 58, 40, .13); border-left: 4px solid #c93a28; font-size: 1rem;}
.rp-dev h3 {font-family: var(--rp-head) !important; font-weight: 800 !important; font-size: 1.7rem !important; line-height: 1.05 !important;
    margin: 0 0 6px !important; padding: 0 !important; border: 0 !important; color: var(--body-text-color) !important;}
.rp-dev p {margin: 0 0 10px; font-size: 1.04rem; line-height: 1.55;}
.rp-dev a {display: inline-block; padding: 7px 16px 6px; border-radius: 8px; background: var(--rp-ink); border: 2px solid #14a3c7; color: #fff !important;
    font-weight: 700; font-size: 1.02rem; text-decoration: none !important;}
.rp-dev a:hover {background: #16323f;}
.rp-dev a:focus-visible {outline: 3px solid #ee8b1f; outline-offset: 2px;}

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

/* base de datos de la flota */
.rp-fleet {display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin: 14px 0 6px;}
.rp-fleet > div {min-width: 0; border-radius: 14px; padding: 18px 20px 18px; border: 1px solid var(--border-color-primary); border-top: 7px solid var(--c, #14a3c7);
    background: var(--background-fill-secondary);}
.rp-fleet h3 {font-family: var(--rp-head) !important; font-weight: 800 !important; font-size: 1.65rem !important; line-height: 1.05 !important; margin: 0 0 6px !important;
    padding: 0 !important; border: 0 !important; color: var(--body-text-color) !important;}
.rp-fleet p {margin: 0; font-size: 1.06rem; line-height: 1.55;}
.rp-nowadd {display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; margin: 14px 0 4px;}
.rp-nowadd > div {min-width: 0; padding: 14px 18px 14px; border-radius: 12px;}
.rp-nowadd .rp-now {background: rgba(31, 122, 82, .14); border-left: 6px solid #1f7a52;}
.rp-nowadd .rp-add {background: rgba(238, 139, 31, .13); border-left: 6px dashed #ee8b1f;}
.rp-nowadd b {display: block; font-weight: 800; font-size: 1.1rem; margin-bottom: 3px; color: var(--body-text-color);}
.rp-nowadd p {margin: 0; font-size: 1.04rem; line-height: 1.55;}

/* límites */
.rp-limits {margin: 12px 0 0 !important; padding: 0 !important; list-style: none !important; display: grid; gap: 0;}
.rp-limits li {list-style: none !important; padding: 13px 0 13px 22px !important; border-top: 1px solid var(--border-color-primary); position: relative; font-size: 1.1rem; line-height: 1.6; margin: 0;}
.rp-limits li:first-child {border-top: 0;}
.rp-limits li::before {content: ""; position: absolute; left: 0; top: 1.15em; width: 10px; height: 10px; border-radius: 2px; background: #ee8b1f;}
.rp-limits b {font-weight: 700;}

/* cierre */
.rp-end {margin: 12px 0 6px; border-radius: 20px; color: #fff; padding: 40px 46px;
    background: repeating-linear-gradient(90deg, rgba(255,255,255,.055) 0 3px, transparent 3px 28px), linear-gradient(135deg, #0f1f2b 0%, #15303e 62%, #0e4a5b 100%);}
.rp-end h2 {font-family: var(--rp-head) !important; font-weight: 800 !important; font-size: 2.8rem !important; line-height: 1 !important; margin: 0 0 12px !important;
    color: #fff !important; border: 0 !important; padding: 0 !important;}
.rp-end p {font-size: 1.2rem !important; line-height: 1.6 !important; color: #e6f4f7 !important; margin: 0 !important; max-width: 44em;}

@media (max-width: 1100px) {
  .rp-ml.rp-four {grid-template-columns: repeat(2, minmax(0, 1fr));}
}

@media (max-width: 860px) {
  .rp-top {grid-template-columns: repeat(2, minmax(0, 1fr)); grid-template-rows: none; grid-auto-rows: auto;}
  .rp-title {grid-column: 1 / -1; grid-row: auto; order: -1; padding: 28px 22px 26px;}
  .rp-t1, .rp-t2 {grid-column: 1 / -1; grid-row: auto; height: 210px;}
  .rp-t3, .rp-t4 {grid-column: auto; grid-row: auto; height: 170px;}
  .rp-title h1 {font-size: 3.4rem !important;}
  .rp-flow {grid-template-columns: minmax(0, 1fr);}
  .rp-flow > div, .rp-flow > div:first-child, .rp-flow > div:last-child {margin-left: 0; margin-top: -1px; border-radius: 0; padding-right: 22px;}
  .rp-flow > div:first-child {margin-top: 0; border-radius: 14px 14px 0 0;}
  .rp-flow > div:last-child {border-radius: 0 0 14px 14px;}
  .rp-flow > div:not(:last-child)::after {display: none;}
  .rp-sec {grid-template-columns: minmax(0, 1fr); padding: 32px 2px 30px;}
  .rp-flowsec h2, .rp-sec h2 {font-size: 2.1rem !important;}
  .rp-qa, .rp-brands, .rp-ml, .rp-ml.rp-four, .rp-out, .rp-vz, .rp-fleet, .rp-nowadd, .rp-band, .rp-devs {grid-template-columns: minmax(0, 1fr);}
  .rp-ex {grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px;}
  .rp-ex-txt {grid-column: 1 / -1;}
  .rp-id {font-size: 1.55rem;}
  .rp-band {padding: 28px 24px;}
  .rp-end {padding: 28px 22px;}
  .rp-end h2 {font-size: 2.2rem !important;}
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

# Tamaño en píxeles de cada gráfico (para reservar su espacio mientras carga)
_IMG = {"1_ranking_flota.png": (2020, 1752), "2_linea_de_tiempo.png": (1780, 1600), "3_niveles_y_anomalia.png": (2495, 980),
        "5_anomalia_vs_horas.png": (1696, 1110)}

# Estado de cada fila de la tabla horaria (igual en los dos idiomas): normal / sin confirmar / excursión
_TRACE_STATE = ["", "", "", "rp-warn", "rp-bad"]

HOME = {
    "es": {
        "lead": "Software que usa aprendizaje automático para anticipar fallas y temperaturas fuera de rango en contenedores "
                "refrigerados Carrier y StarCool, a partir de los registros que sus controladores ya guardan.",
        "points": [
            "Avisa con 6, 12 y 24 horas de anticipación",
            "Explica cada aviso con motivos en palabras",
            "Tiene en cuenta el calor de Guayaquil",
            "Pensado también como base de datos virtual de toda la flota",
        ],
        "cap_carrier": "Carrier NaturaLINE",
        "cap_star": "Star Cool",
        "cap_ctrl": "Controlador y compresor",
        "cap_unit": "Unidad de refrigeración",
        "alt_carrier": "Contenedor refrigerado Carrier NaturaLINE",
        "alt_star": "Unidades de refrigeración Star Cool",
        "alt_ctrl": "Controlador y compresor de una unidad Star Cool",
        "alt_unit": "Unidad de refrigeración Carrier con su logotipo",
        # de los registros a una lista de prioridades
        "flow_h": "De los registros a una lista de prioridades",
        "flow": [
            ("Registros del equipo", "Lecturas de temperatura, corriente y presiones, más las alarmas y eventos que el controlador guarda durante todo el viaje."),
            ("Más de 40 señales", "Con lo que ya ocurrió calcula errores de temperatura, tendencias, esfuerzo del equipo, alarmas recientes y horas de calor."),
            ("Modelos de ML", "Árboles con gradiente estiman la probabilidad de salir de rango o de una alarma; un bosque de aislamiento mide qué tan raro es el comportamiento."),
            ("Ranking y motivos", "Cada contenedor recibe un nivel BAJO, MEDIO o ALTO, sus probabilidades y las señales que explican el aviso."),
        ],
        # para qué sirve
        "use_h": "Para qué sirve",
        "use_p": "Ayuda a decidir qué contenedores merecen atención primero. Para cada contenedor de la flota, el software responde "
                 "cuatro preguntas.",
        "qa": [
            ("¿Cuál va primero?", "Asigna un nivel BAJO, MEDIO o ALTO y ordena la flota para que los ALTO aparezcan arriba."),
            ("¿Se saldrá de rango?", "Calcula la probabilidad de que la temperatura de control salga del rango permitido en las próximas 6, 12 y 24 horas."),
            ("¿Habrá una alarma?", "Calcula la probabilidad de que el equipo registre una alarma nueva en esos mismos plazos."),
            ("¿Por qué lo marca?", "Cada aviso trae sus motivos en palabras, por ejemplo «alarmas en las últimas 24 h: 2 (habitual 0)»."),
        ],
        # datos
        "data_h": "Los datos que recibe",
        "data_p": "El software no se conecta al equipo en tiempo real: trabaja con el registro que el controlador de cada contenedor "
                  "guarda durante el viaje. Sea de la marca que sea, lo convierte en dos tablas comunes: lecturas (sensores) y "
                  "eventos (lo que ocurrió).",
        "brands": [
            ("Carrier", "Transicold, registrador DataCORDER",
             "Temperaturas de suministro y retorno, consigna, ambiente, humedad, corriente del compresor y presiones de succión y descarga, más alarmas, descongelamientos, apagados y cambios de consigna.",
             ["Consigna", "Aire de suministro", "Aire de retorno", "Ambiente", "Humedad", "Corriente", "Presión de succión", "Presión de descarga"], "#2f9e44"),
            ("StarCool", "Star Cool, software StarView",
             "Lecturas a intervalo fijo de las mismas variables, más temperatura del evaporador y frecuencia del compresor, y filas de alarmas y avisos.",
             ["Consigna", "Aire de suministro", "Aire de retorno", "Ambiente", "Humedad", "Corriente", "Presiones", "Evaporador", "Frecuencia del compresor"], "#14a3c7"),
        ],
        "brand_note": "Solo necesita la fecha y una temperatura de aire (suministro o retorno). Si el registro no trae alguna columna, la omite y sigue con las demás; si no trae la consigna, la estima a partir de la propia temperatura.",
        "trace_h": "Un viaje de la simulación, hora a hora",
        "trace_p": "Así se ve el contenedor CMAU5650235 (Carrier, consigna 2 °C) en la madrugada del 1 de febrero. Las primeras columnas son datos del registro; las otras las calcula el software.",
        "legend": ["Del registro", "Calculado por el software", "Del modelo de ML"],
        "trace_cols": ["Hora", "Consigna (°C)", "Suministro (°C)", "Corriente (A)", "Error de control (°C)", "Estado", "Riesgo de salir de rango en 6 h"],
        "trace_rows": [
            ("02:00", "2,0", "2,2", "4,8", "+0,2", "normal", "68 %"),
            ("04:00", "2,0", "2,3", "4,6", "+0,3", "normal", "88 %"),
            ("06:00", "2,0", "3,9", "0,1", "+1,9", "normal", "100 %"),
            ("07:00", "2,0", "4,9", "0,1", "+2,9", "fuera de ±2 °C, sin confirmar", "100 %"),
            ("08:00", "2,0", "5,6", "0,1", "+3,6", "excursión confirmada", "100 %"),
        ],
        "events_h": "Eventos de ese día",
        "events": [
            ("05:11", "Apagado del equipo"),
            ("16:04", "Encendido del equipo"),
            ("19:12", "Alarma AL051, gravedad 2"),
            ("21:00", "La alarma AL051 se despeja"),
        ],
        "trace_note": "La corriente cae a 0,1 A a las 05:00 (el equipo se apagó a las 05:11) y la temperatura de suministro empieza a subir. "
                      "A las 07:00 el error supera 2 °C por primera vez; a las 08:00 se repite y recién entonces cuenta como excursión, porque "
                      "debe durar dos lecturas seguidas. Seis horas antes, a las 02:00, el riesgo ya era de 68 %: ninguna señal por sí sola "
                      "se veía fuera de lo normal, pero el modelo reaccionó a pequeños cambios en varias a la vez.",
        # cómo se extraen los registros
        "ex_h": "Cómo se extraen los registros",
        "ex_p": "El software no se conecta al contenedor: parte del registro que el controlador guarda durante el viaje y que se baja con un dispositivo de descarga. En los equipos Carrier se hace así.",
        "ex_figs": [
            ("descarga_modulo.jpg", 480, 744, "El módulo de descarga se conecta al controlador de la unidad Carrier.",
             "Módulo de descarga naranja conectado al controlador dentro de una unidad Carrier"),
            ("descarga_lector.jpg", 499, 786, "Dispositivo URA, según el rótulo del video: lector portátil con pantalla y botones de flechas.",
             "Lector portátil naranja con pantalla y botones de flechas, frente a una unidad Carrier"),
        ],
        "ex_dev_h": "Dispositivos que leen los datos",
        "ex_devs": [
            ("URA (USB RS232 Adapter)",
             "AM-Solution lo ofrece como herramienta de servicio para contenedores refrigerados. Entre sus funciones está la descarga de datos del equipo, y lo lista como compatible con Carrier, Thermo King, Star Cool y Daikin.",
             "", "Ver el URA en la página de AM-Solution", "https://am-solution.com/innovative-parts/ura/"),
            ("UHA ML3 (USB Host Adapter)",
             "AM-Solution lo ofrece para controladores Carrier ML2i y ML3: sirve para bajar datos del controlador, cargar software y hacer funciones de servicio.",
             "Aviso de AM-Solution: en esa página indica que las primeras versiones de este adaptador (AMS2000-003 y AMS2000-012) están descontinuadas, que no deben seguir usándose y que las reemplaza el UHA 2.0 (AMS2000-020).",
             "Ver el UHA ML3 en la página de AM-Solution", "https://am-solution.com/innovative-parts/uha-ml3/"),
        ],
        "ex_steps": [
            ("Se conecta el dispositivo", "Un dispositivo de descarga se conecta al controlador de la unidad Carrier. Puede ser un módulo, como el de la primera foto, o un lector portátil, como el de la segunda."),
            ("Se baja el registro", "El controlador entrega el registro que guardó durante el viaje: lecturas de temperatura, corriente y presiones, más las alarmas y eventos."),
            ("Pasa al software", "Ese registro se pasa a un reporte de texto o CSV, que es lo que lee el software. Desde ahí todo el análisis es automático."),
        ],
        "ex_note": "Capturas de un video de capacitación sobre cómo descargar el registro de una unidad Carrier; los rótulos en inglés son del video original.",
        # cómo funciona
        "how_h": "Cómo trabaja con esos datos",
        "how_steps": [
            ("Ordena el tiempo",
             "Lleva las lecturas de cada contenedor a una cuadrícula de una hora, para que Carrier y StarCool sean comparables. "
             "Rellena huecos de hasta 3 horas; los más largos quedan vacíos en vez de inventar datos."),
            ("Calcula más de 40 señales",
             "Usa solo lo ocurrido hasta cada hora, nunca el futuro. Las principales: el error de control (temperatura de control menos "
             "consigna; es el aire de suministro, o el de retorno si la carga es congelada), su media, variabilidad y pendiente en 3, 6, 12 y 24 horas, y la "
             "diferencia entre aire de retorno y de suministro. Del esfuerzo del equipo toma la corriente y las presiones frente a lo "
             "normal de ese mismo contenedor. Del calor, la temperatura ambiente máxima de 24 horas y las horas sobre 30 °C en 24 y 72 horas. "
             "Del historial, las alarmas recientes por tipo, las horas desde la última, los apagados y los descongelamientos."),
            ("Se etiqueta sola",
             "No hay que marcar fallas a mano: el propio registro dice qué pasó después. Una excursión es salir de ±2 °C (carga refrigerada) o "
             "±3 °C (congelada) durante al menos dos lecturas seguidas. Se ignoran los descongelamientos, las 2 horas posteriores y las 12 horas de "
             "enfriamiento tras iniciar el viaje, cambiar la consigna o encender el equipo. Para las alarmas, la etiqueta es «habrá una alarma "
             "nueva de gravedad 2 o más en las próximas horas»."),
            ("Entrena y se valida por contenedor",
             "Entrena un clasificador para cada objetivo y plazo y lo evalúa con contenedores que no vio: ninguno se usa a la vez para aprender y "
             "para probar. Con esas predicciones calibra las probabilidades y mide AUC, precisión y sensibilidad."),
            ("Estima probabilidades y asigna el nivel",
             "Para cada hora de cada contenedor calcula la probabilidad de salir de rango y de una alarma nueva a 6, 12 y 24 horas, más la puntuación de "
             "anomalía. Nivel ALTO: probabilidad de 40 % o más, ya fuera de rango o una alarma crítica en 24 horas. MEDIO: probabilidad de 10 % o más, "
             "cualquier alarma en 24 horas o una anomalía extrema. BAJO: nada de lo anterior."),
            ("Explica el aviso",
             "Compara cada señal con lo habitual en la flota (mediana y desviación robusta de las horas sin problemas) y escribe las tres que más se alejan, "
             "por ejemplo «presión de succión vs su base: +42 % (habitual +0 %)»."),
        ],
        # modelos
        "ml_h": "Los modelos de machine learning: los que usa y los que podría usar",
        "ml_p": "Hoy el software combina tres modelos de aprendizaje automático con una validación estricta y algunas reglas directas. "
                "Los árboles con gradiente son el motor principal: los datos son tablas de señales numéricas, con huecos y con relaciones que no "
                "son lineales (el calor pesa más cuando el compresor ya trabaja forzado). Esos árboles manejan los valores que faltan sin "
                "rellenarlos y entrenan en segundos en un servidor pequeño.",
        "ml_used_h": "Lo que usa hoy",
        "ml_used": [
            ("Modelo", "Árboles con gradiente", "HistGradientBoosting, de scikit-learn. Son seis clasificadores: dos objetivos (salir de rango y alarma nueva) por tres plazos (6, 12 y 24 horas). Cada uno suma 200 árboles de profundidad 5."),
            ("Calibración", "Regresión isotónica", "Corrige el exceso de confianza de los árboles. Se ajusta con predicciones sobre contenedores que el modelo no vio, para que «40 %» se parezca a 40 % de casos reales."),
            ("Modelo", "Bosque de aislamiento", "IsolationForest, con 200 árboles sobre 12 señales. No necesita fallas etiquetadas: mide qué tan raro es el comportamiento actual frente a la flota y lo expresa de 0 a 1."),
            ("Validación", "Partición por contenedor", "StratifiedGroupKFold de 5 grupos. Evita que filas casi idénticas del mismo viaje caigan a la vez en entrenamiento y prueba, lo que haría parecer mejor al modelo de lo que es."),
            ("Explicación", "Línea base robusta", "Mediana y desviación absoluta mediana de cada señal en las horas sin problemas. Con ella el software escribe los motivos de cada aviso."),
            ("Reglas", "Lo que ya está pasando", "Estar fuera de rango o tener una alarma crítica en las últimas 24 horas es nivel ALTO sin esperar al modelo: no se predice lo que ya ocurrió."),
        ],
        "ml_opt_h": "Lo que se podría sumar",
        "ml_opt_p": "Alternativas que encajan con este tipo de datos. No están implementadas: cuál conviene depende de cuántos viajes con fallas reales haya para entrenarlas.",
        "ml_opt_badge": "No implementado",
        "ml_opt": [
            ("Regresión logística", "Un modelo lineal, muy fácil de explicar.", "Sirve de punto de comparación: si los árboles no la superan con claridad, no hacen falta."),
            ("Random Forest y Extra Trees", "Bosques de árboles independientes, menos sensibles a los ajustes finos.", "Útiles como segunda opinión dentro de un conjunto de modelos."),
            ("XGBoost, LightGBM y CatBoost", "Otras implementaciones de árboles con gradiente.", "Con más datos pueden rendir algo mejor y ofrecen más controles de ajuste."),
            ("Modelos de supervivencia", "Cox o bosques de supervivencia: estiman cuánto falta para la falla en lugar de responder sí o no en 6, 12 o 24 horas.", "Piden que las fallas queden registradas con fecha precisa. Servirían también para cruzar fallas con la edad del equipo."),
            ("Redes recurrentes y transformadores", "LSTM, GRU, redes convolucionales temporales: leen la secuencia completa de lecturas en vez de señales resumidas.", "Piden miles de viajes con fallas; con pocas, memorizan en lugar de aprender."),
            ("Autocodificadores y One-Class SVM", "Otras formas de medir lo raro. El autocodificador aprende a reconstruir el comportamiento normal y marca lo que no logra reproducir.", "Podrían complementar al bosque de aislamiento."),
            ("Detección de cambios", "CUSUM o PELT: detectan derivas lentas, como una presión de succión que sube día tras día.", "Útiles para fallas que se desarrollan en días, no en horas."),
            ("SHAP e intervalos conformes", "SHAP reparte cada predicción entre las señales que la causaron; la predicción conforme agrega un margen de confianza a cada probabilidad.", "Darían explicaciones más finas y probabilidades con rango."),
        ],
        "tools_label": "Hecho con",
        "tools": ["Python", "scikit-learn", "pandas", "NumPy", "Gradio"],
        # lo que entrega
        "out_h": "Lo que entrega",
        "out_p": "Por cada contenedor arma una ficha, y con toda la flota una tabla ordenada por riesgo y los gráficos que siguen.",
        "out_points": [
            "El nivel: BAJO, MEDIO o ALTO",
            "La probabilidad de salir de rango y de una alarma nueva, a 6, 12 y 24 horas",
            "La anomalía, de 0 a 1: qué tan raro es el comportamiento frente a la flota",
            "Los motivos del aviso, en palabras",
        ],
        "f_id": "MRKU|3460940",
        "f_meta": "Carrier, consigna −18 °C",
        "f_big": "100 %",
        "f_bigtxt": "probabilidad de salir del rango en las próximas 6 horas",
        "f_why": ["Alarmas en las últimas 24 h: 2 (habitual 0)",
                  "Temperatura de control vs consigna, ahora: +5,0 (habitual 0,0)"],
        "f_note": "Ficha de ejemplo, con datos simulados.",
        "rep_h": "La tabla de la flota",
        "rep_cols": ["Contenedor", "Marca", "Nivel", "Sale de rango en 12 h", "Alarma nueva en 12 h", "Anomalía", "Motivos"],
        "rep_rows": [
            ("MRKU3460940", "Carrier", "HIGH", "100 %", "—", "0,96", "alarmas en las últimas 24 h: 2 (habitual 0); temperatura de control vs consigna: +5,0"),
            ("MSKU9872669", "StarCool", "MEDIUM", "0 %", "—", "0,96", "alarmas en las últimas 24 h: 1 (habitual 0); presión de succión vs su base: +41 %; frecuencia del compresor vs su base: +87 %"),
            ("CMAU0296290", "StarCool", "LOW", "0 %", "2 %", "0,67", "sin señales inusuales"),
        ],
        "rep_note": "Filas reales de una corrida con 80 viajes simulados de clima Guayaquil; los motivos se muestran abreviados. El guion (—) en la alarma indica que ya hubo una alarma en ese plazo, así que no hay una «nueva» que predecir.",
        # gráficos
        "viz_h": "Los gráficos que produce",
        "viz_p": "Cuatro gráficos de esa misma corrida. Cada uno muestra cómo el software convierte los datos en una decisión.",
        "viz_k": ["Qué se ve", "Cómo lo arma el software", "En esta corrida"],
        "viz": [
            ("1_ranking_flota.png", "Ranking de riesgo de la flota",
             "Los 12 contenedores que más atención necesitan al final de su registro. Cada uno tiene dos barras: azul para la probabilidad de salir del rango en 12 horas y turquesa para la de una alarma nueva en ese plazo.",
             "Toma la última lectura válida de cada contenedor, calcula sus probabilidades y ordena por nivel. Una barra gris llena significa que ya está fuera de rango: no hay nada que predecir. Si ya hubo una alarma en el plazo, la barra de alarma queda vacía.",
             "La flota queda con <b>8 contenedores en ALTO, 8 en MEDIO y 64 en BAJO</b>; cinco ya están fuera de rango. MRKU3460940 tiene 100 % de probabilidad de excursión en 12 h y dos alarmas recientes. FCIU4079575 es MEDIO: su probabilidad de alarma pasa del 10 % y su señal más inusual es una presión de succión 42 % sobre su base."),
            ("2_linea_de_tiempo.png", "Un contenedor en detalle: el riesgo hora por hora",
             "Tres paneles con el mismo eje de tiempo para CMAU5650235. Arriba, cuántos grados se aleja la temperatura de control de la consigna; en medio, la temperatura ambiente; abajo, el riesgo calculado por el modelo.",
             "Repite el cálculo en cada hora del viaje. La banda clara es el rango permitido (±2 °C) y las zonas grises son excursiones. En el panel de riesgo, azul es excursión en 6 h, naranja en 24 h y verde primera alarma en 12 h; las líneas punteadas marcan los umbrales de 10 % (vigilar) y 40 % (alerta). Se cortan en los descongelamientos y justo después de una perturbación, donde subir de temperatura es esperable.",
             "El ambiente oscila entre unos 20 y 39 °C. Hacia el 1 y el 5 de febrero hay <b>dos excursiones</b> (hasta 10,7 y 9,4 °C sobre la consigna). Antes de cada una, el riesgo a 24 h ya estaba en 100 % y el de 6 h subió a entre 68 y 88 % unas seis horas antes: ese margen es la anticipación del modelo."),
            ("3_niveles_y_anomalia.png", "Niveles de riesgo y anomalía de la flota",
             "A la izquierda, el porcentaje de contenedores en cada nivel; a la derecha, la distribución de la puntuación de anomalía.",
             "La anomalía compara el último registro de cada contenedor con el comportamiento de toda la flota, de 0 (normal) a 1 (muy raro). No es una probabilidad de falla: un contenedor puede ser raro y estar bien. Por eso el nivel combina las probabilidades, las reglas y la anomalía, y no depende solo de esta última.",
             "<b>80 % de los contenedores quedan en BAJO, 10 % en MEDIO y 10 % en ALTO.</b> La mediana de la anomalía es 0,74 y 34 de 80 pasan de 0,8. Los 8 contenedores ALTO tienen anomalía alta, pero 21 de los 64 BAJO también pasan de 0,8: la anomalía sola no basta para decidir."),
            ("5_anomalia_vs_horas.png", "Anomalía frente a horas de viaje",
             "Cada punto es un contenedor: en horizontal, las horas de viaje (entre unas 290 y 660, es decir, de 12 a 28 días) y en vertical, su puntuación de anomalía. El color indica la marca: rojo es Carrier y azul es StarCool.",
             "Ubica cada contenedor según las horas que duró su registro y su anomalía, para comprobar si los viajes largos se ven más raros. Si hubiera relación, los puntos formarían una pendiente; una nube sin forma quiere decir que no la hay. Con los mismos datos se separa la lista de contenedores con anomalía mayor de 0,8 y más de 400 horas, para revisarlos primero.",
             "La nube <b>no tiene pendiente</b>: hay viajes cortos y largos con anomalías altas y bajas, y los dos colores se mezclan. Hay <b>21 contenedores con anomalía &gt; 0,8 y más de 400 h</b>: 6 están en ALTO, 4 en MEDIO y 11 en BAJO. Estos últimos son raros, pero sin señales de falla cercana."),
        ],
        # base de datos de la flota
        "fleet_h": "Una base de datos virtual de toda la flota",
        "fleet_p": "Además de avisar viaje por viaje, el software está pensado para ser el registro virtual de todos los contenedores refrigerados: cada unidad con su número, su marca, su historial y su nivel de riesgo, siempre a la vista y ordenable.",
        "fleet_cards": [
            ("Un registro por contenedor", "Cada unidad queda identificada por su número, con sus viajes, alarmas, excursiones de temperatura y niveles de riesgo, de modo que su historia se acumula viaje tras viaje.", "#14a3c7"),
            ("Los más viejos", "Con el año de fabricación de cada unidad, la misma tabla se ordena por antigüedad y se cruza con las fallas: se ve si los equipos más viejos alarman y se salen de rango más seguido.", "#ee8b1f"),
            ("Los que más fallarían", "El ranking de riesgo se completa con el historial: las unidades con más excursiones y alarmas, y las que el modelo ve más cerca de fallar, suben al principio de la lista.", "#c93a28"),
        ],
        "now_h": "Hoy",
        "now_p": "Identifica cada contenedor por su número, calcula su riesgo, anomalía y motivos, y arma su línea de tiempo. Cada análisis se hace con los registros que recibe y no guarda historial entre sesiones.",
        "add_h": "Se agregaría",
        "add_p": "Un almacén permanente por contenedor, el año de fabricación y los mantenimientos de cada unidad, y vistas por antigüedad y por tendencia de fallas. Los modelos de supervivencia estimarían qué unidades fallarán antes según su edad y su historial.",
        "fleet_t_h": "Así se vería la tabla de la flota",
        "fleet_t_p": "Contenedores de la flota simulada de 80, ordenados por número de excursiones. Las dos últimas columnas, con línea punteada, son las que se agregarían.",
        "fleet_cols": ["Contenedor", "Marca", "Horas registradas", "Excursiones", "Alarmas", "Nivel al final", "Año de fabricación", "Edad"],
        "fleet_rows": [
            ("FCIU3882047", "StarCool", "575", "32", "35", "HIGH"),
            ("SEGU6746758", "Carrier", "476", "23", "4", "HIGH"),
            ("MRKU3460940", "Carrier", "630", "19", "22", "HIGH"),
            ("FCIU9229209", "Carrier", "464", "17", "2", "HIGH"),
            ("FCIU3024325", "Carrier", "498", "14", "15", "HIGH"),
        ],
        "fleet_note": "En la flota simulada, 14 de 80 contenedores tuvieron al menos una excursión (127 en total) y se registraron 192 alarmas. El año de fabricación no viene en los registros de los equipos: saldría del inventario de la flota.",
        # desempeño
        "eval_h": "Qué tan bien acierta, en la simulación",
        "eval_p": "Con la misma corrida, el software mide su desempeño en contenedores que no vio al entrenar. El AUC dice qué tan bien ordena los casos (0,5 es azar y 1 es perfecto). La precisión es cuántos avisos ALTO eran reales; la sensibilidad, cuántos eventos reales captó.",
        "eval_cols": ["Plazo", "AUC", "Precisión nivel ALTO", "Sensibilidad nivel ALTO", "Episodios avisados antes"],
        "eval_rows": [
            ("6 horas", "0,91", "0,91", "0,73", "20 de 20"),
            ("12 horas", "0,81", "0,97", "0,50", "17 de 18"),
            ("24 horas", "0,71", "0,87", "0,33", "17 de 17"),
        ],
        "eval_note": "Predicción de salir de rango. Un episodio es una excursión nueva; «avisado antes» significa que el riesgo llegó a 10 % o más antes de que empezara, con una anticipación mediana de 3 horas. La predicción de alarmas nuevas es más débil a 12 y 24 horas (precisión media de 0,13 y 0,14). Con pocos contenedores con fallas, estas cifras cambian mucho de una corrida a otra.",
        # calor
        "heat_h": "Pensado para el calor de Guayaquil",
        "heat_p1": "Guayaquil es un puerto caliente: el equipo trabaja más y falla más. Por eso el modelo mira la temperatura ambiente máxima de 24 horas, las horas sobre 30 °C en 24 y 72 horas y la diferencia entre el ambiente y la consigna.",
        "heat_p2": "Los datos simulados de esta página usan un clima de 21 a 39 °C con ciclo de día y noche, como se ve en el gráfico de línea de tiempo.",
        "scale_cap": "Clima simulado de Guayaquil: 21 a 39 °C",
        "scale_tick": ("30 °C", "cuenta como hora de calor"),
        # límites
        "lim_h": "Alcances y límites",
        "lim": [
            ("Se probó solo con datos simulados.", "Las cifras de esta página muestran que el procedimiento funciona; no prueban que acierte en contenedores reales. Con registros reales, lo primero que entrega el software es una tabla de evaluación que mide qué tan bien predice con esa flota."),
            ("Los formatos de exportación son una suposición informada.", "Carrier y StarCool no publican la estructura exacta de sus archivos y el .dcx de Carrier es binario: el software lee reportes de texto o CSV y admite una correspondencia manual de columnas, sin cambiar código."),
            ("El catálogo de alarmas de StarCool no está verificado.", "Falta compararlo con el manual oficial de cada modelo."),
            ("Los motivos comparan una señal a la vez.", "Un aviso puede salir con «sin señales inusuales» cuando el riesgo viene de varios cambios pequeños a la vez, como en la tabla horaria de arriba."),
            ("Las caídas de energía repentinas son difíciles de anticipar.", "Limitan la sensibilidad de cualquier modelo basado en estos registros."),
            ("Es una herramienta de apoyo para priorizar inspecciones.", "No reemplaza la revisión previa al viaje (PTI) ni el monitoreo del fabricante."),
        ],
        # cierre
        "end_h": "Del registro al aviso, con su explicación",
        "end_p": "Reefer Predictor lee los registros de Carrier y StarCool, estima qué contenedores tienen más probabilidad de salir de rango o de dar una alarma, los ordena y escribe el porqué de cada aviso.",
    },
    "en": {
        "lead": "Software that uses machine learning to anticipate failures and out-of-range temperatures in Carrier and StarCool "
                "reefer containers, from the logs their controllers already keep.",
        "points": [
            "Warns 6, 12 and 24 hours ahead",
            "Explains every warning in plain words",
            "Accounts for Guayaquil's heat",
            "Also designed as a virtual database of the whole fleet",
        ],
        "cap_carrier": "Carrier NaturaLINE",
        "cap_star": "Star Cool",
        "cap_ctrl": "Controller and compressor",
        "cap_unit": "Refrigeration unit",
        "alt_carrier": "Carrier NaturaLINE reefer container",
        "alt_star": "Star Cool refrigeration units",
        "alt_ctrl": "Controller and compressor of a Star Cool unit",
        "alt_unit": "Carrier refrigeration unit with its logo",
        "flow_h": "From the logs to a priority list",
        "flow": [
            ("Unit logs", "Temperature, current and pressure readings, plus the alarms and events the controller records throughout the trip."),
            ("Over 40 signals", "From what already happened it computes temperature errors, trends, unit effort, recent alarms and hours of heat."),
            ("ML models", "Gradient-boosted trees estimate the chance of leaving the range or raising an alarm; an isolation forest measures how unusual the behaviour is."),
            ("Ranking and reasons", "Each container gets a LOW, MEDIUM or HIGH level, its probabilities and the signals that explain the warning."),
        ],
        "use_h": "What it is for",
        "use_p": "It helps decide which containers deserve attention first. For every container in the fleet, the software answers "
                 "four questions.",
        "qa": [
            ("Which one goes first?", "It assigns a LOW, MEDIUM or HIGH level and sorts the fleet so the HIGH ones appear on top."),
            ("Will it leave the range?", "It computes the chance that the control temperature leaves the allowed range in the next 6, 12 and 24 hours."),
            ("Will it raise an alarm?", "It computes the chance that the unit records a new alarm in those same time windows."),
            ("Why is it flagged?", "Every warning comes with its reasons in plain words, for example “alarms in the last 24 h: 2 (usual 0)”."),
        ],
        "data_h": "The data it receives",
        "data_p": "The software does not connect to the unit in real time: it works with the log that each container's controller keeps "
                  "during the trip. Whatever the brand, it turns it into two common tables: readings (sensors) and events (what happened).",
        "brands": [
            ("Carrier", "Transicold, DataCORDER recorder",
             "Supply and return air temperatures, setpoint, ambient, humidity, compressor current and suction and discharge pressures, plus alarms, defrosts, power-offs and setpoint changes.",
             ["Setpoint", "Supply air", "Return air", "Ambient", "Humidity", "Current", "Suction pressure", "Discharge pressure"], "#2f9e44"),
            ("StarCool", "Star Cool, StarView software",
             "Fixed-interval readings of the same variables, plus evaporator temperature and compressor frequency, and alarm and warning rows.",
             ["Setpoint", "Supply air", "Return air", "Ambient", "Humidity", "Current", "Pressures", "Evaporator", "Compressor frequency"], "#14a3c7"),
        ],
        "brand_note": "It only needs the date and one air temperature (supply or return). If a log lacks a column, it skips it and carries on with the rest; if the setpoint is missing, it estimates it from the temperature itself.",
        "trace_h": "One simulated trip, hour by hour",
        "trace_p": "This is container CMAU5650235 (Carrier, setpoint 2 °C) in the early hours of 1 February. The first columns are data from the log; the others are computed by the software.",
        "legend": ["From the log", "Computed by the software", "From the ML model"],
        "trace_cols": ["Time", "Setpoint (°C)", "Supply (°C)", "Current (A)", "Control error (°C)", "State", "Chance of leaving range in 6 h"],
        "trace_rows": [
            ("02:00", "2.0", "2.2", "4.8", "+0.2", "normal", "68 %"),
            ("04:00", "2.0", "2.3", "4.6", "+0.3", "normal", "88 %"),
            ("06:00", "2.0", "3.9", "0.1", "+1.9", "normal", "100 %"),
            ("07:00", "2.0", "4.9", "0.1", "+2.9", "outside ±2 °C, not yet confirmed", "100 %"),
            ("08:00", "2.0", "5.6", "0.1", "+3.6", "excursion confirmed", "100 %"),
        ],
        "events_h": "Events that day",
        "events": [
            ("05:11", "Unit powered off"),
            ("16:04", "Unit powered on"),
            ("19:12", "Alarm AL051, severity 2"),
            ("21:00", "Alarm AL051 clears"),
        ],
        "trace_note": "Current drops to 0.1 A at 05:00 (the unit powered off at 05:11) and the supply temperature starts to climb. "
                      "At 07:00 the error exceeds 2 °C for the first time; at 08:00 it repeats and only then counts as an excursion, because "
                      "it has to last two readings in a row. Six hours earlier, at 02:00, the risk was already 68 %: no single signal "
                      "looked unusual, but the model reacted to small changes in several of them at once.",
        "ex_h": "How the logs are extracted",
        "ex_p": "The software does not connect to the container: it starts from the log the controller keeps during the trip, which is downloaded with a download device. On Carrier units it is done like this.",
        "ex_figs": [
            ("descarga_modulo.jpg", 480, 744, "The download module connects to the Carrier unit's controller.",
             "Orange download module connected to the controller inside a Carrier unit"),
            ("descarga_lector.jpg", 499, 786, "URA device, as labelled in the video: a handheld reader with a screen and arrow buttons.",
             "Orange handheld reader with a screen and arrow buttons, in front of a Carrier unit"),
        ],
        "ex_dev_h": "Devices that read the data",
        "ex_devs": [
            ("URA (USB RS232 Adapter)",
             "AM-Solution offers it as a service tool for refrigerated containers. Among its functions is downloading the unit's data, and it lists it as compatible with Carrier, Thermo King, Star Cool and Daikin.",
             "", "See the URA on AM-Solution's page", "https://am-solution.com/innovative-parts/ura/"),
            ("UHA ML3 (USB Host Adapter)",
             "AM-Solution offers it for Carrier ML2i and ML3 controllers: it downloads data from the controller, uploads software and performs service functions.",
             "Notice from AM-Solution: on that page it states that the first versions of this adapter (AMS2000-003 and AMS2000-012) are discontinued, must no longer be used, and are replaced by the UHA 2.0 (AMS2000-020).",
             "See the UHA ML3 on AM-Solution's page", "https://am-solution.com/innovative-parts/uha-ml3/"),
        ],
        "ex_steps": [
            ("The device is connected", "A download device is connected to the Carrier unit's controller. It can be a module, as in the first photo, or a handheld reader, as in the second."),
            ("The log is downloaded", "The controller hands over the log it kept during the trip: temperature, current and pressure readings, plus the alarms and events."),
            ("It goes into the software", "That log is turned into a text or CSV report, which is what the software reads. From there on, the whole analysis is automatic."),
        ],
        "ex_note": "Screenshots from a training video on downloading the log of a Carrier unit; the English captions come from the original video.",
        "how_h": "How it works with that data",
        "how_steps": [
            ("Lines up the time",
             "Brings each container's readings to a one-hour grid so Carrier and StarCool are comparable. It fills gaps of up to 3 hours; "
             "longer ones stay empty instead of inventing data."),
            ("Computes over 40 signals",
             "Uses only what happened up to each hour, never the future. The main ones: the control error (control temperature minus setpoint; "
             "supply air, or return air for frozen cargo), its mean, variability and slope over 3, 6, 12 and 24 hours, and the difference between return and supply air. "
             "For unit effort it takes current and pressures against that same container's normal. For heat, the highest ambient temperature in 24 hours and "
             "the hours above 30 °C in 24 and 72 hours. For history, recent alarms by type, hours since the last one, power-offs and defrosts."),
            ("Labels itself",
             "Nothing has to be marked by hand: the log itself says what happened next. An excursion is leaving ±2 °C (chilled cargo) or ±3 °C (frozen) "
             "for at least two readings in a row. Defrosts, the 2 hours after them and the 12 hours of pull-down after the trip starts, the setpoint changes "
             "or the unit powers on are ignored. For alarms, the label is “a new alarm of severity 2 or more in the next hours”."),
            ("Trains and validates by container",
             "Trains one classifier per target and time window and tests it on containers it has not seen: no container is used for both learning and "
             "testing. With those predictions it calibrates the probabilities and measures AUC, precision and recall."),
            ("Estimates probabilities and sets the level",
             "For every hour of every container it computes the chance of leaving the range and of a new alarm at 6, 12 and 24 hours, plus the anomaly score. "
             "HIGH: probability of 40 % or more, already out of range, or a critical alarm in 24 hours. MEDIUM: probability of 10 % or more, any alarm "
             "in 24 hours or an extreme anomaly. LOW: none of those."),
            ("Explains the warning",
             "Compares each signal with the fleet's usual value (median and robust spread of the trouble-free hours) and writes the three that stray "
             "furthest, for example “suction pressure vs own baseline: +42 % (usual +0 %)”."),
        ],
        "ml_h": "The machine learning models: those it uses and those it could use",
        "ml_p": "Today the software combines three machine learning models with strict validation and a few direct rules. "
                "Gradient-boosted trees are the main engine: the data are tables of numeric signals, with gaps and non-linear relationships "
                "(heat matters more when the compressor is already working hard). These trees handle missing values without filling them in "
                "and train in seconds on a small server.",
        "ml_used_h": "What it uses today",
        "ml_used": [
            ("Model", "Gradient-boosted trees", "HistGradientBoosting, from scikit-learn. Six classifiers: two targets (leaving the range and a new alarm) times three time windows (6, 12 and 24 hours). Each adds up 200 trees of depth 5."),
            ("Calibration", "Isotonic regression", "Corrects the trees' overconfidence. It is fitted with predictions on containers the model has not seen, so that “40 %” is close to 40 % of real cases."),
            ("Model", "Isolation forest", "IsolationForest, 200 trees over 12 signals. It needs no labelled failures: it measures how unusual current behaviour is against the fleet and expresses it from 0 to 1."),
            ("Validation", "Split by container", "5-fold StratifiedGroupKFold. It stops almost identical rows of the same trip from landing in both training and testing, which would make the model look better than it is."),
            ("Explanation", "Robust baseline", "Median and median absolute deviation of every signal in the trouble-free hours. The software uses it to write the reasons for each warning."),
            ("Rules", "What is already happening", "Being out of range or having a critical alarm in the last 24 hours is level HIGH without waiting for the model: what already happened is not predicted."),
        ],
        "ml_opt_h": "What could be added",
        "ml_opt_p": "Alternatives that fit this kind of data. They are not implemented: which one makes sense depends on how many trips with real failures exist to train them.",
        "ml_opt_badge": "Not implemented",
        "ml_opt": [
            ("Logistic regression", "A linear model, very easy to explain.", "A point of comparison: if the trees do not clearly beat it, they are not needed."),
            ("Random Forest and Extra Trees", "Forests of independent trees, less sensitive to fine tuning.", "Useful as a second opinion inside an ensemble of models."),
            ("XGBoost, LightGBM and CatBoost", "Other implementations of gradient-boosted trees.", "With more data they may do slightly better and offer more tuning controls."),
            ("Survival models", "Cox or survival forests: they estimate how long until failure instead of answering yes or no within 6, 12 or 24 hours.", "They need failures recorded with a precise date. They would also let failures be crossed with the age of the unit."),
            ("Recurrent networks and transformers", "LSTM, GRU, temporal convolutional networks: they read the whole sequence of readings instead of summary signals.", "They need thousands of trips with failures; with few, they memorise instead of learning."),
            ("Autoencoders and One-Class SVM", "Other ways to measure what is unusual. An autoencoder learns to rebuild normal behaviour and flags what it cannot reproduce.", "They could complement the isolation forest."),
            ("Change detection", "CUSUM or PELT: they detect slow drifts, such as a suction pressure that rises day after day.", "Useful for failures that develop over days, not hours."),
            ("SHAP and conformal intervals", "SHAP splits each prediction among the signals that caused it; conformal prediction adds a confidence margin to each probability.", "They would give finer explanations and probabilities with a range."),
        ],
        "tools_label": "Built with",
        "tools": ["Python", "scikit-learn", "pandas", "NumPy", "Gradio"],
        "out_h": "What it delivers",
        "out_p": "For every container it builds a card, and for the whole fleet a table sorted by risk and the charts that follow.",
        "out_points": [
            "The level: LOW, MEDIUM or HIGH",
            "The chance of leaving the range and of a new alarm, at 6, 12 and 24 hours",
            "The anomaly, from 0 to 1: how unusual the behaviour is against the fleet",
            "The reasons for the warning, in plain words",
        ],
        "f_id": "MRKU|3460940",
        "f_meta": "Carrier, setpoint −18 °C",
        "f_big": "100 %",
        "f_bigtxt": "chance of leaving the range in the next 6 hours",
        "f_why": ["Alarms in the last 24 h: 2 (usual 0)",
                  "Control temperature vs setpoint, now: +5.0 (usual 0.0)"],
        "f_note": "Example card, with simulated data.",
        "rep_h": "The fleet table",
        "rep_cols": ["Container", "Brand", "Level", "Leaves range in 12 h", "New alarm in 12 h", "Anomaly", "Reasons"],
        "rep_rows": [
            ("MRKU3460940", "Carrier", "HIGH", "100 %", "—", "0.96", "alarms in last 24 h: 2 (usual 0); control temp vs setpoint (now): +5.0"),
            ("MSKU9872669", "StarCool", "MEDIUM", "0 %", "—", "0.96", "alarms in last 24 h: 1 (usual 0); suction pressure vs own baseline: +41 %; compressor frequency vs own baseline: +87 %"),
            ("CMAU0296290", "StarCool", "LOW", "0 %", "2 %", "0.67", "no unusual signals"),
        ],
        "rep_note": "Real rows from a run on 80 simulated Guayaquil-climate trips; the reasons are shown shortened. A dash (—) under alarm means an alarm already happened in that window, so there is no “new” one to predict.",
        "viz_h": "The charts it produces",
        "viz_p": "Four charts from that same run. Each one shows how the software turns data into a decision.",
        "viz_k": ["What you see", "How the software builds it", "In this run"],
        "viz": [
            ("1_ranking_flota.png", "Fleet risk ranking",
             "The 12 containers that need the most attention at the end of their log. Each has two bars: blue for the chance of leaving the temperature range in 12 hours and turquoise for the chance of a new alarm in that time.",
             "It takes each container's last valid reading, computes its probabilities and sorts by level. A full gray bar means it is already out of range: there is nothing to predict. If an alarm already happened in the window, the alarm bar stays empty.",
             "The fleet ends up with <b>8 containers at HIGH, 8 at MEDIUM and 64 at LOW</b>; five are already out of range. MRKU3460940 has a 100 % chance of an excursion within 12 h and two recent alarms. FCIU4079575 is MEDIUM: its alarm probability is above 10 % and its most unusual signal is a suction pressure 42 % above its baseline."),
            ("2_linea_de_tiempo.png", "One container in detail: risk hour by hour",
             "Three panels sharing one time axis for CMAU5650235. Top: how many degrees the control temperature is from the setpoint; middle: ambient temperature; bottom: the risk computed by the model.",
             "It repeats the calculation at every hour of the trip. The light band is the allowed range (±2 °C) and the gray zones are excursions. In the risk panel, blue is an excursion within 6 h, orange within 24 h and green a first alarm within 12 h; dotted lines mark the 10 % (watch) and 40 % (alert) thresholds. Lines have gaps during defrosts and right after a disturbance, where a temperature rise is expected.",
             "Ambient swings between about 20 and 39 °C. Around 1 and 5 February there are <b>two excursions</b> (up to 10.7 and 9.4 °C above setpoint). Before each one the 24 h risk was already at 100 % and the 6 h risk rose to between 68 and 88 % about six hours earlier: that margin is the model's lead time."),
            ("3_niveles_y_anomalia.png", "Risk levels and anomaly of the fleet",
             "Left, the share of containers at each level; right, the distribution of the anomaly score.",
             "The anomaly compares each container's last reading with the behaviour of the whole fleet, from 0 (normal) to 1 (very unusual). It is not a failure probability: a container can be unusual and fine. That is why the level combines the probabilities, the rules and the anomaly instead of relying on the anomaly alone.",
             "<b>80 % of containers end up at LOW, 10 % at MEDIUM and 10 % at HIGH.</b> The median anomaly is 0.74 and 34 of 80 are above 0.8. All 8 HIGH containers have a high anomaly, but 21 of the 64 LOW ones are also above 0.8: anomaly alone is not enough to decide."),
            ("5_anomalia_vs_horas.png", "Anomaly versus trip hours",
             "Each dot is a container: trip hours on the horizontal axis (about 290 to 660, i.e. 12 to 28 days) and its anomaly score on the vertical axis. Colour shows the brand: red is Carrier and blue is StarCool.",
             "It places each container by the hours its log lasted and its anomaly, to check whether long trips look more unusual. If there were a relationship, the dots would form a slope; a shapeless cloud means there is none. The same data gives the list of containers with anomaly above 0.8 and more than 400 hours, to check them first.",
             "The cloud <b>has no slope</b>: short and long trips show both high and low anomaly, and the two colours mix. <b>21 containers have anomaly &gt; 0.8 and more than 400 h</b>: 6 are HIGH, 4 MEDIUM and 11 LOW. The last ones are unusual but show no sign of a near failure."),
        ],
        "fleet_h": "A virtual database of the whole fleet",
        "fleet_p": "Besides warning trip by trip, the software is designed to be the virtual register of all refrigerated containers: each unit with its number, brand, history and risk level, always in view and sortable.",
        "fleet_cards": [
            ("One record per container", "Each unit is identified by its number, with its trips, alarms, temperature excursions and risk levels, so its history builds up trip after trip.", "#14a3c7"),
            ("The oldest ones", "With the year of manufacture of each unit, the same table sorts by age and is crossed with failures: you can see whether older units alarm and leave the range more often.", "#ee8b1f"),
            ("The ones most likely to fail", "The risk ranking is completed with history: units with the most excursions and alarms, and those the model sees closest to failing, rise to the top of the list.", "#c93a28"),
        ],
        "now_h": "Today",
        "now_p": "It identifies each container by its number, computes its risk, anomaly and reasons, and builds its timeline. Each analysis uses the logs it receives and keeps no history between sessions.",
        "add_h": "What would be added",
        "add_p": "A permanent store per container, the year of manufacture and the maintenance of each unit, and views by age and by failure trend. Survival models would estimate which units will fail first given their age and history.",
        "fleet_t_h": "How the fleet table would look",
        "fleet_t_p": "Containers from the simulated fleet of 80, sorted by number of excursions. The last two columns, with a dotted line, are the ones that would be added.",
        "fleet_cols": ["Container", "Brand", "Hours recorded", "Excursions", "Alarms", "Level at the end", "Year of manufacture", "Age"],
        "fleet_rows": [
            ("FCIU3882047", "StarCool", "575", "32", "35", "HIGH"),
            ("SEGU6746758", "Carrier", "476", "23", "4", "HIGH"),
            ("MRKU3460940", "Carrier", "630", "19", "22", "HIGH"),
            ("FCIU9229209", "Carrier", "464", "17", "2", "HIGH"),
            ("FCIU3024325", "Carrier", "498", "14", "15", "HIGH"),
        ],
        "fleet_note": "In the simulated fleet, 14 of 80 containers had at least one excursion (127 in total) and 192 alarms were recorded. The year of manufacture is not in the units' logs: it would come from the fleet inventory.",
        "eval_h": "How well it scores, in the simulation",
        "eval_p": "On the same run, the software measures its performance on containers it did not see while training. AUC says how well it ranks the cases (0.5 is chance and 1 is perfect). Precision is how many HIGH warnings were real; recall, how many real events it caught.",
        "eval_cols": ["Window", "AUC", "HIGH-level precision", "HIGH-level recall", "Episodes warned in advance"],
        "eval_rows": [
            ("6 hours", "0.91", "0.91", "0.73", "20 of 20"),
            ("12 hours", "0.81", "0.97", "0.50", "17 of 18"),
            ("24 hours", "0.71", "0.87", "0.33", "17 of 17"),
        ],
        "eval_note": "Prediction of leaving the range. An episode is a new excursion; “warned in advance” means the risk reached 10 % or more before it started, with a median lead time of 3 hours. New-alarm prediction is weaker at 12 and 24 hours (average precision of 0.13 and 0.14). With few failing containers, these figures change a lot between runs.",
        "heat_h": "Built for Guayaquil's heat",
        "heat_p1": "Guayaquil is a hot port: units work harder and fail more. That is why the model looks at the highest ambient temperature in 24 hours, the hours above 30 °C in 24 and 72 hours and the gap between ambient and setpoint.",
        "heat_p2": "The simulated data on this page use a 21 to 39 °C climate with a day and night cycle, as seen in the timeline chart.",
        "scale_cap": "Simulated Guayaquil climate: 21 to 39 °C",
        "scale_tick": ("30 °C", "counts as a hot hour"),
        "lim_h": "Scope and limits",
        "lim": [
            ("It has only been tested on simulated data.", "The figures on this page show that the procedure works; they do not prove it will be right on real containers. With real logs, the first thing the software delivers is an evaluation table that measures how well it predicts for that fleet."),
            ("The export formats are an informed assumption.", "Carrier and StarCool do not publish the exact layout of their files and Carrier's .dcx is binary: the software reads text or CSV reports and accepts a manual column mapping, with no code changes."),
            ("The StarCool alarm catalogue is unverified.", "It still has to be compared with the official manual for each model."),
            ("The reasons compare one signal at a time.", "A warning can come out as “no unusual signals” when the risk comes from several small changes at once, as in the hourly table above."),
            ("Sudden power losses are hard to anticipate.", "They limit the recall of any model based on these logs."),
            ("It is a support tool for prioritising inspections.", "It does not replace the pre-trip inspection (PTI) or the manufacturer's monitoring."),
        ],
        "end_h": "From the log to the warning, with its explanation",
        "end_p": "Reefer Predictor reads Carrier and StarCool logs, estimates which containers are most likely to leave the range or raise an alarm, sorts them and writes the reason for each warning.",
    },
}


# ----------------------------------------------------------------------------------------- piezas
def brandbar_html(lang: str) -> str:
    return f'<div class="rp-bar"><span class="rp-mark">RP</span><b>{NAME}</b></div>'


def _tile(cls: str, key: str, x: str, y: str, z: str, caption: str, alt: str) -> str:
    """Un recorte de una de las dos fotos: ``x``/``y`` es el punto de interés y ``z`` el acercamiento."""
    return (
        f'<figure class="rp-tile {cls}" style="--x:{x};--y:{y};--z:{z}">'
        f'<img src="{FOTOS[key]}" alt="{escape(alt)}" loading="eager" onerror="this.style.display=\'none\'">'
        f"<figcaption>{escape(caption)}</figcaption></figure>"
    )


def hero_html(lang: str) -> str:
    """Collage de fotos de contenedores con el título del software."""
    h = HOME[lang]
    points = "".join(f"<li>{escape(p)}</li>" for p in h["points"])
    return (
        '<section class="rp-top">'
        + _tile("rp-t1", "carrier", "28%", "50%", "1", h["cap_carrier"], h["alt_carrier"])
        + _tile("rp-t2", "starcool", "50%", "60%", "1", h["cap_star"], h["alt_star"])
        + _tile("rp-t3", "starcool", "60.5%", "66%", "1.5", h["cap_ctrl"], h["alt_ctrl"])
        + _tile("rp-t4", "carrier", "29.7%", "41.7%", "1.8", h["cap_unit"], h["alt_unit"])
        + f'<div class="rp-title"><h1>{NAME}</h1><p class="rp-lead">{escape(h["lead"])}</p><ul class="rp-points">{points}</ul></div>'
        "</section>"
    )


def _table(cols: list[str], rows: list[tuple], col_cls: list[str], pills: dict[int, str] | None = None, state: list[str] | None = None,
           state_col: int | None = None, last_wide: bool = False) -> str:
    """Tabla HTML. ``col_cls`` da la clase de cada columna; ``pills`` marca columnas que son un nivel (HIGH/MEDIUM/LOW)."""
    head = "".join(f'<th class="{c}">{escape(t)}</th>' if c else f"<th>{escape(t)}</th>" for t, c in zip(cols, col_cls))
    body = []
    for r, row in enumerate(rows):
        tds = []
        for i, c in enumerate(col_cls):
            val = row[i] if i < len(row) else "—"
            cls = c
            if state is not None and i == state_col and state[r]:
                cls = f"{c} {state[r]}".strip()
            if last_wide and i == len(col_cls) - 1:
                cls = f"{cls} rp-last".strip()
            inner = escape(val)
            if pills and i in pills:
                inner = f'<span class="rp-pill rp-{val}">{LEVEL[pills[i]][val]}</span>'
            tds.append(f'<td class="{cls}">{inner}</td>' if cls else f"<td>{inner}</td>")
        body.append("<tr>" + "".join(tds) + "</tr>")
    return f'<div class="rp-tablewrap"><table class="rp-table"><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'


def home_html(lang: str) -> str:
    h = HOME[lang]
    esc = escape

    # ---- de los registros a una lista de prioridades
    colors = ["#0f1f2b", "#14a3c7", "#ee8b1f", "#1f7a52"]
    flow = "".join(f'<div style="--c:{c}"><h3>{esc(t)}</h3><p>{esc(p)}</p></div>' for (t, p), c in zip(h["flow"], colors))

    # ---- para qué sirve
    qa = "".join(f"<div><h3>{esc(q)}</h3><p>{esc(a)}</p></div>" for q, a in h["qa"])

    # ---- datos
    brands = "".join(
        f'<div class="rp-brand" style="--c:{c}"><h3>{esc(n)}</h3><p class="rp-prod">{esc(tag)}</p><p>{esc(txt)}</p>'
        f'<ul class="rp-chips">{"".join(f"<li>{esc(s)}</li>" for s in chips)}</ul></div>'
        for n, tag, txt, chips, c in h["brands"]
    )
    legend = "".join(f'<li style="--c:{c}">{esc(t)}</li>' for t, c in zip(h["legend"], ["#14a3c7", "#ee8b1f", "#1f7a52"]))
    trace = _table(h["trace_cols"], h["trace_rows"], ["", "rp-num", "rp-num", "rp-num", "rp-num rp-calc", "rp-calc", "rp-num rp-pred"],
                   state=_TRACE_STATE, state_col=5)
    events = "".join(f"<li><b>{esc(t)}</b><span>{esc(e)}</span></li>" for t, e in h["events"])

    # ---- cómo se extraen los registros
    ex_figs = "".join(
        f'<figure><img src="{RAW}/img/{file}" alt="{esc(alt)}" width="{w}" height="{ht}" loading="lazy"><figcaption>{esc(cap)}</figcaption></figure>'
        for file, w, ht, cap, alt in h["ex_figs"]
    )
    ex_steps = "".join(
        f'<li><span class="rp-n">{i}</span><div><h3>{esc(t)}</h3><p>{esc(p)}</p></div></li>'
        for i, (t, p) in enumerate(h["ex_steps"], start=1)
    )

    ex_dev = f'<p class="rp-subh">{esc(h["ex_dev_h"])}</p><div class="rp-devs">' + "".join(
        f'<div class="rp-dev"><h3>{esc(name)}</h3><p>{esc(txt)}</p>'
        + (f'<p class="rp-dev-note">{esc(note)}</p>' if note else "")
        + f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(link)}</a></div>'
        for name, txt, note, link, url in h["ex_devs"]
    ) + "</div>"

    # ---- cómo funciona
    steps = "".join(
        f'<li><span class="rp-n">{i}</span><div><h3>{esc(t)}</h3><p>{esc(p)}</p></div></li>'
        for i, (t, p) in enumerate(h["how_steps"], start=1)
    )

    # ---- modelos
    used = "".join(
        f'<div class="rp-mc"><span class="rp-badge">{esc(k)}</span><h3>{esc(n)}</h3><p>{esc(t)}</p></div>'
        for k, n, t in h["ml_used"]
    )
    opt = "".join(
        f'<div class="rp-mc rp-opt"><span class="rp-badge">{esc(h["ml_opt_badge"])}</span><h3>{esc(n)}</h3><p>{esc(t)}</p><p class="rp-when">{esc(w)}</p></div>'
        for n, t, w in h["ml_opt"]
    )
    tools = "".join(f"<li>{esc(t)}</li>" for t in h["tools"])

    # ---- lo que entrega
    outs = "".join(f"<li>{esc(p)}</li>" for p in h["out_points"])
    why = "".join(f"<li>{esc(w)}</li>" for w in h["f_why"])
    ficha = (
        '<div class="rp-ficha">'
        f'<div class="rp-ficha-top"><span class="rp-id">{esc(h["f_id"]).replace("|", "<br>")}</span>'
        f'<span class="rp-stamp rp-lv-HIGH">{LEVEL[lang]["HIGH"]}</span></div>'
        f'<div class="rp-meta">{esc(h["f_meta"])}</div>'
        f'<div class="rp-big">{esc(h["f_big"])}</div><p class="rp-bigtxt">{esc(h["f_bigtxt"])}</p>'
        f'<ul class="rp-why">{why}</ul><p class="rp-note">{esc(h["f_note"])}</p></div>'
    )
    report = _table(h["rep_cols"], h["rep_rows"], ["rp-cid", "", "", "rp-num", "rp-num", "rp-num", ""], pills={2: lang}, last_wide=True)

    # ---- gráficos
    vk = h["viz_k"]
    viz = "".join(
        f'<div class="rp-viz"><h3>{esc(title)}</h3>'
        f'<div class="rp-shot"><img src="{RAW}/ejemplos/{file}" alt="{esc(title)}" width="{_IMG[file][0]}" height="{_IMG[file][1]}" loading="lazy"></div>'
        f'<div class="rp-vz"><div><span class="rp-k">{esc(vk[0])}</span><p>{esc(see)}</p></div><div><span class="rp-k">{esc(vk[1])}</span><p>{esc(how)}</p></div>'
        f'<div class="rp-eg"><span class="rp-k">{esc(vk[2])}</span><p>{ex}</p></div></div></div>'
        for file, title, see, how, ex in h["viz"]
    )

    # ---- base de datos de la flota
    cards = "".join(f'<div style="--c:{c}"><h3>{esc(t)}</h3><p>{esc(p)}</p></div>' for t, p, c in h["fleet_cards"])
    fleet_tbl = _table(h["fleet_cols"], h["fleet_rows"], ["rp-cid", "", "rp-num", "rp-num", "rp-num", "", "rp-future", "rp-future"], pills={5: lang})

    # ---- desempeño y calor
    evalt = _table(h["eval_cols"], h["eval_rows"], ["", "rp-num", "rp-num", "rp-num", "rp-num"])
    tick_b, tick_s = h["scale_tick"]
    lim = "".join(f"<li><b>{esc(b)}</b> {esc(t)}</li>" for b, t in h["lim"])

    return (
        f'<section class="rp-flowsec"><h2>{esc(h["flow_h"])}</h2><div class="rp-flow">{flow}</div></section>'
        f'<section class="rp-sec"><h2>{esc(h["use_h"])}</h2><div class="rp-body"><p>{esc(h["use_p"])}</p>'
        f'<div class="rp-qa">{qa}</div></div></section>'
        f'<section class="rp-sec rp-wide"><h2>{esc(h["data_h"])}</h2><div class="rp-body"><p>{esc(h["data_p"])}</p>'
        f'<div class="rp-brands">{brands}</div><p class="rp-small">{esc(h["brand_note"])}</p>'
        f'<p class="rp-subh">{esc(h["trace_h"])}</p><p>{esc(h["trace_p"])}</p>'
        f'<ul class="rp-legend">{legend}</ul>{trace}'
        f'<p class="rp-subh">{esc(h["events_h"])}</p><ul class="rp-events">{events}</ul>'
        f'<p style="margin-top:14px">{esc(h["trace_note"])}</p></div></section>'
        f'<section class="rp-sec rp-wide"><h2>{esc(h["ex_h"])}</h2><div class="rp-body"><p>{esc(h["ex_p"])}</p>'
        f'<div class="rp-ex">{ex_figs}<div class="rp-ex-txt"><ol class="rp-steps">{ex_steps}</ol></div></div>{ex_dev}'
        f'<p class="rp-small" style="margin-top:12px">{esc(h["ex_note"])}</p></div></section>'
        f'<section class="rp-sec"><h2>{esc(h["how_h"])}</h2><div class="rp-body"><ol class="rp-steps">{steps}</ol></div></section>'
        f'<section class="rp-sec rp-wide"><h2>{esc(h["ml_h"])}</h2><div class="rp-body"><p>{esc(h["ml_p"])}</p>'
        f'<p class="rp-subh">{esc(h["ml_used_h"])}</p><div class="rp-ml">{used}</div>'
        f'<p class="rp-subh">{esc(h["ml_opt_h"])}</p><p>{esc(h["ml_opt_p"])}</p><div class="rp-ml rp-four">{opt}</div>'
        f'<p class="rp-toolslabel">{esc(h["tools_label"])}</p><ul class="rp-tools">{tools}</ul></div></section>'
        f'<section class="rp-sec rp-wide"><h2>{esc(h["out_h"])}</h2><div class="rp-body">'
        f'<div class="rp-out"><div><p>{esc(h["out_p"])}</p><ul>{outs}</ul></div>{ficha}</div>'
        f'<p class="rp-subh">{esc(h["rep_h"])}</p>{report}<p class="rp-small" style="margin-top:10px">{esc(h["rep_note"])}</p></div></section>'
        f'<section class="rp-sec rp-wide"><h2>{esc(h["viz_h"])}</h2><div class="rp-body"><p>{esc(h["viz_p"])}</p>{viz}</div></section>'
        f'<section class="rp-sec rp-wide"><h2>{esc(h["fleet_h"])}</h2><div class="rp-body"><p>{esc(h["fleet_p"])}</p>'
        f'<div class="rp-fleet">{cards}</div>'
        f'<div class="rp-nowadd"><div class="rp-now"><b>{esc(h["now_h"])}</b><p>{esc(h["now_p"])}</p></div>'
        f'<div class="rp-add"><b>{esc(h["add_h"])}</b><p>{esc(h["add_p"])}</p></div></div>'
        f'<p class="rp-subh">{esc(h["fleet_t_h"])}</p><p>{esc(h["fleet_t_p"])}</p>{fleet_tbl}'
        f'<p class="rp-small" style="margin-top:10px">{esc(h["fleet_note"])}</p></div></section>'
        f'<section class="rp-sec rp-wide"><h2>{esc(h["eval_h"])}</h2><div class="rp-body"><p>{esc(h["eval_p"])}</p>{evalt}'
        f'<p class="rp-small" style="margin-top:10px">{esc(h["eval_note"])}</p></div></section>'
        '<section class="rp-band"><div>'
        f'<h2>{esc(h["heat_h"])}</h2><p>{esc(h["heat_p1"])}</p><p>{esc(h["heat_p2"])}</p></div>'
        f'<div class="rp-scale"><div class="rp-scale-cap">{esc(h["scale_cap"])}</div><div class="rp-scale-track">'
        '<div class="rp-scale-bar"></div>'
        '<div class="rp-scale-range" style="left:24%;width:72%"></div>'
        f'<div class="rp-scale-tick" style="left:60%"><b>{esc(tick_b)}</b>{esc(tick_s)}</div>'
        '<span class="rp-scale-end" style="left:0">15 °C</span>'
        '<span class="rp-scale-end" style="right:0">40 °C</span></div></div></section>'
        f'<section class="rp-sec"><h2>{esc(h["lim_h"])}</h2><div class="rp-body"><ul class="rp-limits">{lim}</ul></div></section>'
        f'<section class="rp-end"><h2>{esc(h["end_h"])}</h2><p>{esc(h["end_p"])}</p></section>'
    )
