"""Los seis gráficos del cuaderno, con su explicación (ES / EN), para la pestaña de ejemplos de la web.

Las imágenes están en ``docs/ejemplos/`` del repositorio (se generaron ejecutando el cuaderno completo con 80 viajes
simulados de clima Guayaquil, semilla 11). Los textos usan las cifras de esa corrida. Son datos simulados: sirven para
ver cómo se lee cada gráfico, no prueban nada sobre contenedores reales.
"""

GALERIA = [
    {
        "file": "1_ranking_flota.png",
        "es": {
            "title": "Ranking de riesgo de la flota",
            "what": "Los 12 contenedores que más atención necesitan al final de su registro. Cada uno tiene dos barras: "
                    "<b>azul</b> = probabilidad de salir del rango de temperatura en las próximas 12 horas; "
                    "<b>turquesa</b> = probabilidad de que el equipo registre una alarma nueva en ese plazo.",
            "read": "Una barra <b>gris llena</b> significa que el contenedor <b>ya está fuera de rango</b>: no hay nada que "
                    "predecir, hay que actuar. A la derecha aparece el nivel (ALTO, MEDIO) y debajo la señal más inusual. "
                    "La barra de alarma queda vacía si ya hubo una alarma en ese plazo, así que un contenedor puede ser ALTO "
                    "sin barras.",
            "example": "La flota tiene <b>8 contenedores en ALTO, 8 en MEDIO y 64 en BAJO</b>. Cinco ya están fuera de rango "
                       "(barra gris). MRKU3460940 tiene 100 % de probabilidad de excursión en 12 h y dos alarmas recientes. "
                       "FCIU4079575 es MEDIO: su probabilidad de alarma pasa del 10 % y su señal más inusual es una presión de succión 42 % sobre su base.",
        },
        "en": {
            "title": "Fleet risk ranking",
            "what": "The 12 containers that need the most attention at the end of their log. Each has two bars: "
                    "<b>blue</b> = chance of leaving the temperature range in the next 12 hours; "
                    "<b>turquoise</b> = chance that the unit records a new alarm in that time.",
            "read": "A <b>full gray bar</b> means the container is <b>already out of range</b>: there is nothing to predict, "
                    "act now. On the right you see the level (HIGH, MEDIUM) and, below it, the most unusual signal. The alarm "
                    "bar is empty when an alarm already happened in that window, so a container can be HIGH with no bars.",
            "example": "The fleet has <b>8 containers at HIGH, 8 at MEDIUM and 64 at LOW</b>. Five are already out of range "
                       "(gray bar). MRKU3460940 has a 100 % chance of an excursion within 12 h and two recent alarms. "
                       "FCIU4079575 is MEDIUM: its alarm probability is above 10 % and its most unusual signal is a suction pressure 42 % above its baseline.",
        },
    },
    {
        "file": "2_linea_de_tiempo.png",
        "es": {
            "title": "Un contenedor en detalle: el riesgo a lo largo del viaje",
            "what": "Tres paneles con el mismo eje de tiempo para un solo contenedor (CMAU5650235, consigna de 2 °C). "
                    "Arriba: cuántos °C se aleja la temperatura de control de la consigna. En medio: la temperatura "
                    "ambiente, con su ciclo de día y noche. Abajo: el riesgo calculado por el modelo, hora por hora.",
            "read": "La banda clara del panel superior es el rango permitido (±2 °C) y las zonas grises marcan la "
                    "<b>excursión</b>. En el panel de riesgo, <b>azul</b> = excursión en las próximas 6 h, "
                    "<b>naranja</b> = en las próximas 24 h y <b>verde</b> = primera alarma en las próximas 12 h. Las líneas "
                    "punteadas son los niveles <b>vigilar (10 %)</b> y <b>alerta (40 %)</b>. Las líneas se cortan en los "
                    "descongelamientos y justo después de una perturbación, porque ahí la subida de temperatura es esperada.",
            "example": "El ambiente oscila entre unos 20 y 39 °C. Hacia el 1 y el 5 de febrero hay <b>dos excursiones</b> "
                       "(hasta 10,7 y 9,4 °C sobre la consigna). Antes de cada una, el riesgo a 24 h ya estaba en 100 % y el "
                       "de 6 h subió a 68-88 % unas seis horas antes: ese margen es la anticipación del modelo.",
        },
        "en": {
            "title": "One container in detail: risk through the trip",
            "what": "Three panels sharing one time axis for a single container (CMAU5650235, setpoint 2 °C). Top: how many "
                    "°C the control temperature is from the setpoint. Middle: ambient temperature, with its day and night "
                    "cycle. Bottom: the risk computed by the model, hour by hour.",
            "read": "The light band in the top panel is the allowed range (±2 °C) and the gray zones mark the "
                    "<b>excursion</b>. In the risk panel, <b>blue</b> = excursion within 6 h, <b>orange</b> = within 24 h and "
                    "<b>green</b> = first alarm within 12 h. Dotted lines are the <b>watch (10 %)</b> and <b>alert (40 %)</b> "
                    "levels. Lines have gaps during defrosts and right after a disturbance, where a temperature rise is expected.",
            "example": "Ambient swings between about 20 and 39 °C. Around 1 and 5 February there are <b>two excursions</b> "
                       "(up to 10.7 and 9.4 °C above setpoint). Before each one the 24 h risk was already at 100 % and the "
                       "6 h risk rose to 68-88 % about six hours earlier: that margin is the model's lead time.",
        },
    },
    {
        "file": "3_niveles_y_anomalia.png",
        "es": {
            "title": "Niveles de riesgo y puntuación de anomalía de la flota",
            "what": "A la izquierda, un pastel con el porcentaje de contenedores en cada nivel (BAJO verde, MEDIO naranja, "
                    "ALTO rojo). A la derecha, un histograma de la <b>anomalía</b>: cada barra cuenta cuántos contenedores "
                    "caen en un tramo de 0,05; la curva morada es la forma suavizada.",
            "read": "La anomalía va de 0 (normal) a 1 (muy rara) y compara el último registro con el comportamiento de la "
                    "flota. <b>No es una probabilidad de falla</b>: un contenedor puede ser muy raro y estar bien.",
            "example": "<b>80 % BAJO, 10 % MEDIO y 10 % ALTO</b>. La mayoría de las anomalías está hacia la derecha (mediana "
                       "0,74; 34 de 80 pasan de 0,8). Los 8 contenedores ALTO tienen anomalía alta, pero 21 de los 64 BAJO "
                       "también pasan de 0,8: la anomalía sola no basta para decidir.",
        },
        "en": {
            "title": "Risk levels and anomaly score of the fleet",
            "what": "Left, a pie chart with the share of containers at each level (LOW green, MEDIUM orange, HIGH red). "
                    "Right, a histogram of the <b>anomaly</b> score: each bar counts the containers in a 0.05 band; the "
                    "purple curve is the smoothed shape.",
            "read": "Anomaly goes from 0 (normal) to 1 (very unusual) and compares the last reading with the fleet's "
                    "behaviour. <b>It is not a failure probability</b>: a container can be very unusual and fine.",
            "example": "<b>80 % LOW, 10 % MEDIUM and 10 % HIGH</b>. Most anomaly scores sit on the right (median 0.74; 34 of "
                       "80 are above 0.8). All 8 HIGH containers have a high anomaly, but 21 of the 64 LOW ones are also "
                       "above 0.8: anomaly alone is not enough to decide.",
        },
    },
    {
        "file": "4_anomalia_por_marca.png",
        "es": {
            "title": "Anomalía: Carrier frente a StarCool",
            "what": "Un diagrama de caja por marca. La línea del centro es la mediana, la caja cubre la mitad central de los "
                    "contenedores (del percentil 25 al 75) y los bigotes llegan a los valores extremos.",
            "read": "Sirve para ver si una marca se comporta de forma distinta a la otra y qué tan dispersa es. "
                    "Cajas más altas o más anchas significan comportamientos más raros o más variables.",
            "example": "Carrier (45 contenedores) y StarCool (35) tienen <b>la misma media, 0,65</b>. Carrier es más dispersa "
                       "(caja de 0,33 a 0,90) y StarCool más compacta (de 0,51 a 0,87). Con tan pocos contenedores y datos "
                       "simulados no se puede concluir que una marca sea mejor que la otra.",
        },
        "en": {
            "title": "Anomaly: Carrier versus StarCool",
            "what": "One box plot per brand. The middle line is the median, the box covers the central half of the "
                    "containers (25th to 75th percentile) and the whiskers reach the extreme values.",
            "read": "It shows whether one brand behaves differently from the other and how spread out it is. Taller or "
                    "wider boxes mean more unusual or more variable behaviour.",
            "example": "Carrier (45 containers) and StarCool (35) have <b>the same mean, 0.65</b>. Carrier is more spread out "
                       "(box from 0.33 to 0.90) and StarCool more compact (0.51 to 0.87). With so few containers and "
                       "simulated data, you cannot conclude that one brand is better than the other.",
        },
    },
    {
        "file": "5_anomalia_vs_horas.png",
        "es": {
            "title": "Anomalía frente a horas de viaje",
            "what": "Cada punto es un contenedor: en horizontal las horas de viaje (entre unas 290 y 660, o sea 12 a 28 días) "
                    "y en vertical su puntuación de anomalía. El color indica la marca.",
            "read": "Si hubiera relación entre la duración del viaje y lo raro del comportamiento, los puntos formarían una "
                    "pendiente. Una nube sin forma quiere decir que no la hay. La celda del cuaderno también lista los "
                    "contenedores con anomalía &gt; 0,8 y más de 400 horas, para revisarlos primero.",
            "example": "La nube <b>no tiene pendiente</b>: hay viajes cortos y largos con anomalías altas y bajas. "
                       "Se encontraron <b>21 contenedores con anomalía &gt; 0,8 y más de 400 h</b>: 6 están en ALTO, 4 en MEDIO "
                       "y 11 en BAJO. Estos últimos son raros pero sin señales de falla cercana.",
        },
        "en": {
            "title": "Anomaly versus trip hours",
            "what": "Each dot is a container: trip hours on the horizontal axis (about 290 to 660, i.e. 12 to 28 days) and "
                    "its anomaly score on the vertical axis. Colour shows the brand.",
            "read": "If trip length were related to how unusual the behaviour is, the dots would form a slope. A shapeless "
                    "cloud means there is none. The notebook cell also lists the containers with anomaly &gt; 0.8 and more "
                    "than 400 hours, to check them first.",
            "example": "The cloud <b>has no slope</b>: short and long trips show both high and low anomaly. "
                       "<b>21 containers have anomaly &gt; 0.8 and more than 400 h</b>: 6 are HIGH, 4 MEDIUM and 11 LOW. The "
                       "last ones are unusual but show no sign of a near failure.",
        },
    },
    {
        "file": "6_horas_por_nivel.png",
        "es": {
            "title": "Horas de viaje según el nivel de riesgo",
            "what": "A la izquierda, un diagrama de caja de las horas de viaje en cada nivel (ALTO, MEDIO, BAJO). "
                    "A la derecha, un histograma con la cantidad de contenedores por rango de horas, un color por nivel.",
            "read": "Responde a una pregunta práctica: ¿los viajes más largos son más riesgosos? Si lo fueran, la caja de "
                    "ALTO estaría claramente más arriba que la de BAJO.",
            "example": "El promedio es de <b>482,6 h en ALTO y 468,0 h en BAJO</b>: unas 15 horas de diferencia, pequeña "
                       "frente a la dispersión de los viajes (288 a 662 h). En esta flota el riesgo no depende de cuánto dura "
                       "el viaje, sino de lo que pasa en el equipo (alarmas, temperatura, presiones).",
        },
        "en": {
            "title": "Trip hours by risk level",
            "what": "Left, a box plot of trip hours at each level (HIGH, MEDIUM, LOW). Right, a histogram counting the "
                    "containers per range of hours, one colour per level.",
            "read": "It answers a practical question: are longer trips riskier? If they were, the HIGH box would sit "
                    "clearly higher than the LOW one.",
            "example": "The average is <b>482.6 h for HIGH and 468.0 h for LOW</b>: about 15 hours apart, small next to the "
                       "spread of the trips (288 to 662 h). In this fleet risk does not depend on how long the trip lasts, "
                       "but on what happens in the unit (alarms, temperature, pressures).",
        },
    },
]
