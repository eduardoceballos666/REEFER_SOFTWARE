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
refrigerados **Carrier** (DataCORDER) y **StarCool** (StarView), a partir de los registros de datos de los equipos.
Avisa con 6, 12 y 24 horas de anticipación, da el nivel BAJO / MEDIO / ALTO y explica cada aviso con motivos en palabras.
Tiene en cuenta el calor de Guayaquil y está pensado también como base de datos virtual de toda la flota.
La página explica los modelos de aprendizaje automático que usa y los que podría usar, y cómo trabaja con los datos y los gráficos.
Funciona en español y en inglés.

**EN** · Software that uses machine learning to anticipate failures and out-of-range temperatures in **Carrier**
(DataCORDER) and **StarCool** (StarView) reefer containers, from the units' data logs. It warns 6, 12 and 24 hours ahead,
gives a LOW / MEDIUM / HIGH level and explains every warning in plain words. It accounts for Guayaquil's heat and is also
designed as a virtual database of the whole fleet. The page explains the machine learning models it uses and could use,
and how it works with the data and charts. Works in Spanish and English.

> Probado solo con datos simulados / Only tested on simulated data.
