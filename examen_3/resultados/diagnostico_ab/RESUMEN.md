# Diagnóstico A/B de fuentes E3

Comparación de desarrollo 101–105 en nominal y puerta oculta, con estimadores sin modificar. Las celdas muestran **gemelo propio / referencia oficial**. Cada valor es la media de cinco métricas calculadas por trayectoria; no se interpretan las muestras temporales como independientes.

| Escenario | Método | Segmento | RMSE °C | Sesgo °C | Ancho 95 % °C | Cobertura |
|---|---|---|---:|---:|---:|---:|
| nominal | KF | completa | 0.128 / 0.203 | 0.112 / 0.125 | 0.539 / 0.539 | 93.8 % / 72.8 % |
| nominal | KF | estable | 0.131 / 0.205 | 0.115 / 0.127 | 0.541 / 0.541 | 93.2 % / 72.8 % |
| nominal | PF200 | completa | 0.129 / 0.154 | 0.050 / 0.058 | 0.191 / 0.191 | 44.7 % / 42.3 % |
| nominal | PF200 | estable | 0.128 / 0.155 | 0.050 / 0.061 | 0.194 / 0.197 | 46.1 % / 43.4 % |
| nominal | PF1000 | completa | 0.132 / 0.121 | 0.101 / 0.020 | 0.297 / 0.292 | 64.9 % / 68.7 % |
| nominal | PF1000 | estable | 0.133 / 0.121 | 0.103 / 0.022 | 0.304 / 0.302 | 65.4 % / 71.1 % |
| puerta_oculta | KF | completa | 0.379 / 0.515 | 0.335 / 0.466 | 0.539 / 0.539 | 41.2 % / 32.4 % |
| puerta_oculta | KF | estable | 0.373 / 0.509 | 0.332 / 0.464 | 0.541 / 0.541 | 41.8 % / 33.2 % |
| puerta_oculta | PF200 | completa | 0.149 / 0.125 | 0.009 / -0.027 | 0.179 / 0.170 | 37.0 % / 48.4 % |
| puerta_oculta | PF200 | estable | 0.151 / 0.125 | 0.006 / -0.026 | 0.188 / 0.184 | 38.1 % / 51.5 % |
| puerta_oculta | PF1000 | completa | 0.100 / 0.116 | 0.044 / -0.016 | 0.281 / 0.248 | 71.7 % / 68.0 % |
| puerta_oculta | PF1000 | estable | 0.100 / 0.112 | 0.046 / -0.014 | 0.298 / 0.267 | 75.7 % / 72.5 % |

El gemelo exporta RTD y NTC reconstruidas y calibradas por baños, y pared con sesgo y ruido. La referencia entrega RTD y NTC reconstruidas con parámetros nominales, sin calibración, más voltajes y pared con sesgo y ruido; el adaptador no usa voltajes ni verdad. El filtro recibe únicamente tiempo, extracción térmica, ambiente, tres temperaturas y puerta conocida en nominal; en puerta oculta este campo queda vacío.

Las semillas no emparejan todos los sorteos: cambian los generadores de puerta y de instrumentación. El propio usa RK2 con interpolación de eventos y la referencia RK4 con termostato evaluado al paso. La estabilidad se determinó después de filtrar, exclusivamente para evaluación, exigiendo 600 s desde la primera muestra cerrada posterior a una apertura; es conservadora con resolución temporal de 10 s para ambos simuladores.

En estas cinco semillas, la referencia no mejora de forma consistente: la cobertura de KF baja en ambos escenarios, mientras PF muestra resultados mixtos. No se puede atribuir causalidad a la calibración por separado: también cambian ruido, sesgos, puertas, control e integración. La evidencia no justifica cambiar de fuente ni demuestra que cualquiera de los intervalos esté validado; se recomienda conservar provisionalmente el gemelo propio. Los resultados son de desarrollo, no una nueva evaluación independiente.

Ejecución: `python examen_3/comparacion_ab.py`, `python examen_3/senales_ab.py` y `python examen_3/verificar_ab.py`. La tabla `detalle_por_trayectoria.csv` permite examinar cada semilla. Los rangos mínimo/máximo de cobertura se conservan en `tabla_ab.csv`.
