---
title: Reefer Predictor
emoji: 🧊
colorFrom: gray
colorTo: blue
sdk: gradio
sdk_version: 6.33.0
python_version: "3.12"
app_file: app.py
pinned: false
short_description: Anticipa fallas en reefers Carrier y StarCool con ML
---

# Reefer Predictor

**ES** · Software que usa aprendizaje automático para anticipar fallas y temperaturas fuera de rango en contenedores
refrigerados **Carrier** (DataCORDER) y **StarCool** (StarView), leyendo los registros de datos que ya descargas de los
equipos. Avisa con 6, 12 y 24 horas de anticipación, da el nivel BAJO / MEDIO / ALTO y explica cada aviso con motivos en
palabras. Tiene en cuenta el calor de Guayaquil. Funciona en español y en inglés.
Pruébalo con datos simulados o sube tus propios registros (CSV/TXT/LOG o un ZIP).

**EN** · Software that uses machine learning to anticipate failures and out-of-range temperatures in **Carrier**
(DataCORDER) and **StarCool** (StarView) reefer containers, reading the data logs you already download from the units.
It warns 6, 12 and 24 hours ahead, gives a LOW / MEDIUM / HIGH level and explains every warning in plain words. It
accounts for Guayaquil's heat. Works in Spanish and English.
Try it with simulated data or upload your own logs (CSV/TXT/LOG or a ZIP).

> Probado solo con datos simulados / Only tested on simulated data.
> Código y documentación / Code and docs: https://github.com/eduardoceballos666/REEFER_SOFTWARE
