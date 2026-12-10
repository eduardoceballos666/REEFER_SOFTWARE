# Reefer Predictor

**Reefer Predictor** es el nombre del software; el paquete de Python y el comando se llaman `reefer-predict`.

Programa en Python que **lee los registros de datos (data logs) de contenedores refrigerados Carrier y StarCool** y usa aprendizaje automático para **anticipar fallas y temperaturas fuera de rango** en cada contenedor. Se usa de tres maneras, todas en **español e inglés** (español por defecto): una **interfaz web** (Hugging Face Space), la **línea de comandos** (`--lang en` para inglés) y un **cuaderno** de Jupyter / Colab.

- Interfaz web: https://huggingface.co/spaces/eduardoceballos/REEFER
- Código y cuadernos: https://github.com/eduardoceballos666/REEFER_SOFTWARE

Para cada contenedor entrega:

- **Riesgo de excursión de temperatura**: probabilidad de que la temperatura de control salga del rango permitido en las próximas 6, 12 y 24 horas.
- **Riesgo de alarma**: probabilidad de que el equipo registre una alarma en las próximas 6, 12 y 24 horas.
- **Anomalía**: qué tan raro es el comportamiento actual comparado con lo normal de la flota.
- **Nivel** (BAJO / MEDIO / ALTO) y los **motivos** en palabras: por ejemplo «alarmas en las últimas 24 h: 2 (habitual 0)».

Guayaquil es un puerto muy caliente, así que el equipo trabaja más y falla más. El modelo incluye variables de calor (máxima del ambiente en 24 h, horas sobre 30 °C, diferencia ambiente-consigna) y el simulador usa un clima de Guayaquil por defecto.

## Lo que hay que saber antes de usarlo

1. **Probado solo con datos simulados.** No tuve archivos reales de Carrier ni de StarCool. Las métricas de este proyecto vienen de viajes que simula el propio programa; sirven para comprobar que todo funciona, **no** prueban que acierte con tus contenedores. Hay que entrenarlo con tus registros reales y mirar la evaluación que imprime.
2. **Los formatos de exportación son una suposición informada.** Carrier y StarCool no publican la estructura exacta de sus archivos. El lector reconoce los encabezados por sinónimos (en inglés y español), adivina separador, coma decimal, orden día/mes y °F; si algún archivo no se entiende, se corrige con un archivo `--map` (abajo) sin tocar código.
3. **Los archivos binarios `.dcx` de Carrier no se pueden leer directamente.** Hay que exportarlos desde DataLINE a CSV o texto.
4. **El catálogo de alarmas StarCool está sin verificar.** Está armado a partir de una lista de terceros con inconsistencias; hay que contrastarlo con el manual oficial de tu modelo (`src/reefer_predict/alarms.py`).
5. Es una herramienta de apoyo para priorizar inspecciones, no reemplaza la revisión pre-viaje (PTI) ni el monitoreo del fabricante.

## Instalación

Requiere Python 3.10 o más nuevo.

```bash
pip install -e .            # instala el paquete y el comando reefer-predict
pip install -e ".[web]"     # opcional: agrega Gradio para la interfaz web
pip install -e ".[dev]"     # opcional: agrega pytest para correr las pruebas
```

## Inicio rápido (con datos simulados)

```bash
# 1. Simular 100 viajes con clima de Guayaquil (mitad Carrier, mitad StarCool)
reefer-predict simulate --out registros --n 100 --seed 11

# 2. Ver qué entendió el lector de cada archivo
reefer-predict inspect registros

# 3. Entrenar (imprime la tabla de evaluación y guarda el modelo)
reefer-predict train --logs registros --out modelo_reefer.joblib --report evaluacion_del_modelo.csv

# 4. Evaluar la flota con el modelo entrenado
reefer-predict score --logs registros --model modelo_reefer.joblib \
    --out informe_de_riesgo.csv --timelines lineas_de_tiempo
```

Para usar tus registros reales, reemplaza `registros` por la carpeta donde los guardaste (se leen `.csv`, `.txt`, `.tsv` y `.log`, también en subcarpetas). Para el entrenamiento hacen falta **al menos 6 contenedores**; mientras más viajes (idealmente meses de historia) y más fallas reales haya, mejor aprende.

## Interfaz web

```bash
pip install -e ".[web]"
python app.py               # abre http://127.0.0.1:7860
```

Tiene un selector **Español / English** que cambia toda la página, incluidos los gráficos y los motivos de cada alerta, sin volver a calcular. La página de inicio presenta el software con un collage de fotos de equipos Carrier y StarCool y explica, sin enlaces a archivos del repositorio, para qué sirve, qué datos recibe (con un viaje de ejemplo hora a hora), cómo se extraen los registros de un equipo Carrier (con fotos del dispositivo de descarga), cómo los convierte en señales y probabilidades, los modelos de aprendizaje automático que usa hoy y los que se podrían sumar, los gráficos que produce y cómo leerlos, el desempeño medido en la simulación, el calor de Guayaquil y los límites del software. También describe la idea de usarlo como base de datos virtual de toda la flota (los contenedores más viejos y los que más fallarían), indicando qué hace hoy y qué se agregaría. Cuatro pestañas:

- **Inicio:** esa presentación; no pide nada al visitante.

- **Ejemplos del cuaderno:** los seis gráficos del cuaderno (en `docs/ejemplos/`), cada uno con su explicación. Las fotos y los gráficos se cargan desde este repositorio (`docs/img/` y `docs/ejemplos/`).

- **Demo con datos simulados:** simula viajes (clima de Guayaquil o templado), entrena y muestra los resultados (más o menos 1 minuto con 40 viajes en una computadora normal).
- **Mis registros:** sube archivos CSV/TXT/TSV/LOG (o un ZIP) y se entrena con ellos. Opcionalmente sube «viajes nuevos» para evaluarlos con un modelo entrenado en el historial. Las opciones avanzadas permiten forzar marca, unidad, tolerancias, correspondencia de columnas y fila del encabezado.

Las cuatro pestañas se ven al ejecutar la interfaz en tu computadora. En el Space de Hugging Face (que define `SPACE_ID`) la interfaz es solo la página de inicio, sin pestañas, sin demo y sin subida de archivos; la variable `REEFER_SHOW_TOOLS=1` (o `0`) fuerza mostrar las cuatro pestañas (u ocultarlas) en cualquier lado.

Se descarga el informe, la evaluación y el modelo. En un servidor compartido hay límites (250 contenedores, 300 archivos, 40 MB por archivo); los archivos se borran en cerca de una hora. Si tus registros son confidenciales, ejecuta la interfaz en tu computadora.

**Hugging Face Space.** `scripts/build_space.sh` arma la carpeta del Space (la app y la librería, sin pruebas ni cuadernos) y `space/README.md` trae la configuración. Para actualizarlo:

```bash
bash scripts/build_space.sh
hf upload eduardoceballos/REEFER space_build . --repo-type space
```

Hay un cuaderno listo para Jupyter o Google Colab con el flujo completo y los gráficos: `notebooks/prediccion_de_fallas_reefers.ipynb` (ya trae los resultados de una corrida con datos simulados; con `LOG_DIR = None` simula y con una ruta lee tus registros). La versión para Google Colab está en `notebooks/prediccion_de_fallas_reefers_colab.ipynb` ([abrirla en Colab](https://colab.research.google.com/github/eduardoceballos666/REEFER_SOFTWARE/blob/main/notebooks/prediccion_de_fallas_reefers_colab.ipynb)); su primera celda clona este repositorio si hace falta, así que no hay que subir nada. Los dos cuadernos están completamente en español, con la explicación de cada sección y de cada gráfico, e incluyen una sección de gráficos adicionales de la flota (necesita `seaborn`: `pip install -e ".[notebook]"`).

En `examples/` hay una corrida de muestra: `informe_de_riesgo.csv`, `evaluacion_del_modelo.csv`, `grafico_flota.png` y `grafico_contenedor.png`.

## Cómo sacar los registros de cada equipo

**Carrier Transicold (DataCORDER)**
El DataCORDER guarda la historia del viaje (hasta unos 2 años, normalmente una lectura por hora; el intervalo se configura). Se descarga con DataReader y se abre con el software DataLINE / DataVIEW. En DataLINE abre el archivo, genera el informe de datos crudos (*Raw Data Report*) y guárdalo con *Save Report As* en texto o CSV. Los `.dcx` son el formato propietario y no se leen directamente.

**StarCool (Maersk Container Industry)**
Con StarView conéctate a la unidad, usa *Retrieve from unit* (leer el registro) y guarda el registro como **CSV**. El registro trae lecturas a intervalo fijo y filas de alarmas y avisos.

Los nombres de los menús pueden variar según la versión del programa; si tu herramienta exporta CSV o texto con una fila de encabezados, probablemente funcione.

El identificador del contenedor (formato ISO 6346, por ejemplo `CMAU0296290`) se toma del encabezado del archivo o, si no está ahí, del nombre del archivo. Si no aparece, se usa el nombre del archivo.

## Si tus archivos tienen otros encabezados

Primero mira qué entendió el lector:

```bash
reefer-predict inspect mi_archivo.csv
```

Si falta una columna, el formato se detectó mal o los encabezados están en otra fila, indica la correspondencia con un archivo JSON (nombre canónico → texto exacto del encabezado):

```json
{
  "supply_temp": "Tsup1",
  "return_temp": "Tret",
  "setpoint": "SP",
  "ambient_temp": "T amb"
}
```

```bash
reefer-predict inspect mi_archivo.csv --map mapa.json --header-row 4 --brand carrier --temp-unit F
reefer-predict train --logs registros --map mapa.json
```

Nombres canónicos: `setpoint`, `supply_temp`, `return_temp`, `usda1`, `usda2`, `usda3`, `cargo_temp`, `ambient_temp`, `humidity`, `current_a`, `current_b`, `current_c`, `evap_temp`, `suction_press`, `discharge_press`, `freq`. Lo mínimo para que un contenedor sirva es alguna temperatura de aire (suministro o retorno). Si el archivo no trae la consigna, el programa la estima con la mediana de la temperatura (y se pierde precisión; mejor que venga).

Opciones útiles: `--brand` (fuerza `carrier`, `starcool` o `generic`), `--temp-unit` (fuerza `C` o `F`), `--header-row` (línea del encabezado, empezando en 0).

## Cómo funciona

1. **Lectura.** Cada archivo se convierte a dos tablas comunes: lecturas (consigna, temperaturas, corriente, presiones…) y eventos (alarmas, descongelamientos, pérdida de energía…).
2. **Cuadrícula de tiempo común.** Todo se lleva a pasos de 60 minutos (se puede cambiar con `--step-minutes`). Solo se interpolan huecos interiores cortos (hasta 3 pasos); los huecos largos quedan vacíos, no se inventan datos.
3. **Variables.** Solo con información del pasado (hay una prueba que verifica que no se «mira al futuro»): error de la temperatura de control respecto a la consigna, su inestabilidad, diferencia retorno-suministro, cambio de presiones y corriente respecto a la base del propio contenedor, alarmas recientes y las variables de calor.
4. **Etiquetas automáticas.** No hay que etiquetar nada a mano: una *excursión* es salir de ±2 °C (carga refrigerada) o ±3 °C (carga congelada) durante al menos 2 lecturas seguidas (se cambia con `--tol-chilled` y `--tol-frozen`). Se ignoran los descongelamientos y las horas posteriores a una perturbación (puerta abierta, pérdida de energía), que son subidas esperadas.
5. **Modelo.** `HistGradientBoosting` por cada objetivo y horizonte, validación **por contenedor** (ningún contenedor está a la vez en entrenamiento y prueba), probabilidades calibradas con regresión isotónica, y un `IsolationForest` para la anomalía.

## Cómo leer el informe

| Columna | Significado |
|---|---|
| `nivel` | **ALTO**: alguna probabilidad ≥ 40 %, o ya está fuera de rango, o hubo una alarma crítica (severidad 3) en las últimas 24 h. **MEDIO**: alguna probabilidad ≥ 10 %, o cualquier alarma en las últimas 24 h, o anomalía extrema (≥ 0,99). **BAJO**: ninguna de las anteriores |
| `riesgo_exc_6h` / `12h` / `24h` | probabilidad de excursión de temperatura en ese plazo (queda vacía durante un descongelamiento o justo después de una perturbación, como abrir la puerta o perder energía) |
| `riesgo_alarma_6h` / `12h` / `24h` | probabilidad de una **nueva** alarma; queda vacía si ya se registró una alarma dentro de ese mismo plazo (en ese caso decide la regla de alarmas recientes del nivel) |
| `anomalia` | 0 a 1; cerca de 1 es comportamiento muy poco habitual |
| `en_excursion_ahora` | ya está fuera de rango: no hay nada que predecir, hay que actuar |
| `motivos` | hasta 3 señales que más se alejan de lo habitual en esa flota, en texto (no siempre son la causa exacta del nivel; mira también las probabilidades) |

Las probabilidades están calibradas con la frecuencia de fallas de la flota de entrenamiento. Como las excursiones son raras (un 1-2 % de las horas en la simulación), un 10 % ya es varias veces lo normal; no esperes ver 50 % en la mayoría de los casos. La tabla de evaluación impresa al entrenar dice cuánto se puede confiar en cada nivel:

- `prevalencia`: qué fracción de los momentos termina en excursión o alarma.
- `precision_media`: calidad del ranking considerando esa rareza (más honesta que el AUC cuando el evento es raro).
- `vigilar_*` y `alerta_*`: si actúas al pasar el nivel MEDIO (10 %) o ALTO (40 %): cuántos avisos son correctos (`precision`), cuántos eventos reales se captan (`sensibilidad`) y qué fracción del tiempo hay aviso.
- `episodios_avisados_antes` y `anticipacion_mediana_h`: de los episodios completos de excursión, cuántos tuvieron aviso previo y con cuántas horas de anticipación.

Con datos simulados de Guayaquil (100 viajes, semilla 11) la excursión en 12 h tuvo AUC 0,87 y, en el nivel ALTO, una precisión de 0,90 con sensibilidad de 0,71 (`examples/evaluacion_del_modelo.csv`). La predicción de alarmas fue bastante más floja (precisión media de 0,31 a 12 h). Con pocos contenedores con fallas (unos 15-20), estas cifras cambian mucho de una corrida a otra (con 80 viajes y otra semilla, el AUC a 12 h bajó a 0,81). Las caídas de energía repentinas no se pueden anticipar y limitan la sensibilidad.

## Guayaquil y el calor

- El simulador usa por defecto un clima de Guayaquil (ambiente de unos 21 a 39 °C, con ciclo diario) y más fallas que un clima templado (`--climate temperate` para comparar).
- El modelo incluye `ambient_max24`, `hot_hours_24`, `hot_hours_72` y `amb_minus_sp_mean24`. Si tus archivos no traen temperatura ambiente, esas variables quedan vacías y el modelo funciona con el resto.
- **Entrena con registros de Guayaquil** (o de rutas igual de calientes). En una prueba cruzada, un modelo entrenado en clima templado ordenó casi igual de bien las excursiones simuladas de Guayaquil, pero sus alarmas fueron menos precisas. Es evidencia débil porque el simulador es mío; con datos reales hay que repetir la comparación.

## Uso desde Python

```python
from reefer_predict import load_logs
from reefer_predict.pipeline import train, score
from reefer_predict.i18n import localize_summary

logs, errores = load_logs("registros")
modelo, _ = train(logs)
modelo.save("modelo_reefer.joblib")

tabla, lineas = score(modelo, logs)
print(localize_summary(tabla).head())
```

`lineas` es un diccionario con la línea de tiempo de riesgo de cada contenedor; con `reefer_predict.plots` (`fleet_risk_chart`, `container_timeline_chart`) se dibujan los dos gráficos de `examples/`.

### Gráficos de ejemplo

Producidos por el cuaderno con 80 viajes simulados (clima de Guayaquil, semilla 11). Con datos simulados sirven para aprender a leerlos; no prueban nada sobre contenedores reales.

| | |
|---|---|
| ![Ranking de riesgo de la flota](docs/ejemplos/1_ranking_flota.png) | ![Línea de tiempo de un contenedor](docs/ejemplos/2_linea_de_tiempo.png) |
| ![Niveles de riesgo y anomalía](docs/ejemplos/3_niveles_y_anomalia.png) | ![Anomalía por marca](docs/ejemplos/4_anomalia_por_marca.png) |
| ![Anomalía frente a horas de viaje](docs/ejemplos/5_anomalia_vs_horas.png) | ![Horas de viaje por nivel de riesgo](docs/ejemplos/6_horas_por_nivel.png) |

## Estructura

```
src/reefer_predict/
  readers/      lectura de CSV/TXT y detección de marca
  alarms.py     códigos y textos de alarma → tipo, subsistema, severidad
  features.py   cuadrícula de tiempo, variables y etiquetas
  models.py     entrenamiento, calibración, niveles, explicaciones
  pipeline.py   cargar → entrenar → evaluar
  simulate.py   simulador de viajes con fallas (clima de Guayaquil)
  plots.py      gráficos de flota y de un contenedor
  i18n.py       textos en español e inglés
  cli.py        comando reefer-predict
app.py          interfaz web (Gradio), español e inglés
web_home.py     página de inicio de la interfaz web (presentación del software, ES/EN)
web_ui.py       estilos base y galería de ejemplos de la interfaz web
web_gallery.py  explicación (ES/EN) de cada gráfico de ejemplo
docs/           img/ (fotos de los equipos) y ejemplos/ (gráficos del cuaderno)
space/          configuración del Hugging Face Space (README con metadatos, requirements)
scripts/        build_space.sh: arma la carpeta del Space
tests/          pruebas (pytest; las de la interfaz se omiten si no hay Gradio)
notebooks/      cuaderno de demostración en español
examples/       informe, evaluación y gráficos de muestra
```

Pruebas: `pytest` (tardan un par de minutos porque entrenan modelos con datos simulados).

## Limitaciones conocidas

- Falta validar con registros reales; el simulador usa mi propia física simplificada.
- El modelo aprende de la flota con la que se entrena: hay que reentrenarlo cada cierto tiempo y cuando cambien rutas, equipos o tolerancias.
- No hay lectura en tiempo real ni conexión directa a los equipos: trabaja sobre los archivos que se descargan.
- Una unidad sin alarmas ni excursiones en el historial aporta poco al entrenamiento de esos objetivos; hacen falta fallas reales para aprender de ellas.

## English summary

**Reefer Predictor** (Python package and command: `reefer-predict`) reads the data logs of **Carrier Transicold (DataCORDER)** and **StarCool (StarView)** reefer containers and uses machine learning (gradient-boosted trees, calibrated probabilities, validated by container) to anticipate **out-of-range temperatures** (next 6/12/24 h) and **equipment alarms**, with a LOW / MEDIUM / HIGH level and plain-language reasons. It includes heat features for hot ports such as Guayaquil.

- **Web interface** (Spanish / English toggle): https://huggingface.co/spaces/eduardoceballos/REEFER — run locally with `pip install -e ".[web]" && python app.py`.
- **Command line:** `reefer-predict --lang en simulate | inspect | train | score` (see *Inicio rápido* above; the Spanish docs apply as written).
- **Notebook:** `notebooks/prediccion_de_fallas_reefers.ipynb` (Spanish; call `set_language("en")` for English). The Google Colab version is `notebooks/prediccion_de_fallas_reefers_colab.ipynb` (its first code cell clones this repository if needed, so there is nothing to upload). Both notebooks are fully in Spanish and explain every section and chart.

Important: it has **only been tested on simulated data**, the export layouts of Carrier and StarCool are an informed assumption (fix with a column map), Carrier `.dcx` files must be exported to CSV/text first, and the StarCool alarm catalogue is unverified against the official manual. Train it on your own logs and read the evaluation table before trusting any number.
