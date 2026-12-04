# Resultados definitivos verificados

## E2: error de medición virtual en operación estable

Fuente: `modelo_termico/resultados/campana/metricas.json`, 800 trayectorias simuladas (710000–710799), intervalos fijados con 610000–610099; cobertura agrupada por muestra. RTD y NTC se comparan con Ta; pared con Tw.

| Escenario | Canal | Sesgo °C | RMSE °C | Ancho °C | Cobertura % |
|---|---|---:|---:|---:|---:|
| nominal | RTD | 0.0004 | 0.1530 | 0.5999 | 95.00 |
| nominal | NTC | 0.0009 | 0.3535 | 1.3854 | 94.99 |
| nominal | pared | -0.0050 | 0.2662 | 1.0220 | 94.89 |
| sello_duplicado | RTD | 0.0004 | 0.1530 | 0.6002 | 95.01 |
| sello_duplicado | NTC | 0.0008 | 0.3535 | 1.3850 | 94.98 |
| sello_duplicado | pared | -0.0050 | 0.2662 | 1.0220 | 94.89 |
| falla | RTD | 0.0005 | 0.1531 | 0.6008 | 95.01 |
| falla | NTC | 0.0009 | 0.3536 | 1.3854 | 94.98 |
| falla | pared | -0.0050 | 0.2662 | 1.0220 | 94.89 |
| mejora_ntc | RTD | 0.0004 | 0.1530 | 0.5999 | 95.00 |
| mejora_ntc | NTC | 0.0008 | 0.1814 | 0.7091 | 94.93 |
| mejora_ntc | pared | -0.0050 | 0.2662 | 1.0220 | 94.89 |

Los máximos P95 de Tp nominal/falla son −24,8635/−22,6728 °C. Sin excursiones en 800 ni recuperación observada bajo el criterio declarado; límite binomial bilateral superior 95 % para probabilidad de excursión 0,460 %. Fuentes: `modelo_termico/resultados/campana/convergencia.csv` y `modelo_termico/RESUMEN_CAMPANA.md`. No confundir cobertura de sensores de aire con estimación de producto.

## E3: intervalos predictivos robustos de Tp en operación estable

Fuente: `examen_3/resultados/robusto/resumen_por_escenario.csv`; 40 trayectorias independientes 630001–630040, q calibrado con 620001–620040 y congelado en `60233e5` antes de prueba. Costos orientativos, con concurrencia; no incluyen todo I/O. SD es entre trayectorias.

| Escenario | Método | RMSE °C | Sesgo °C | Ancho medio/máx. °C | Cobertura % | SD pp | Trayectorias ≥95 % | Tiempo µs/muestra |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| nominal | KF | 0.142 | -0.013 | 1.581/1.606 | 100.00 | 0.00 | 100.0 % | 148.2 |
| nominal | PF-200 | 0.116 | 0.014 | 0.659/1.238 | 98.18 | 6.28 | 90.0 % | 549.2 |
| nominal | PF-1000 | 0.117 | 0.000 | 0.668/1.244 | 98.28 | 4.19 | 90.0 % | 815.8 |
| puerta_oculta | KF | 0.305 | 0.232 | 1.581/1.606 | 96.27 | 9.57 | 85.0 % | 156.3 |
| puerta_oculta | PF-200 | 0.146 | -0.048 | 0.653/1.238 | 93.90 | 14.05 | 77.5 % | 583.6 |
| puerta_oculta | PF-1000 | 0.112 | -0.042 | 0.636/1.144 | 98.70 | 3.67 | 92.5 % | 806.6 |
| perdida | KF | 0.308 | 0.234 | 1.581/1.606 | 95.99 | 9.93 | 85.0 % | 151.9 |
| perdida | PF-200 | 0.125 | -0.044 | 0.656/1.238 | 97.25 | 10.10 | 90.0 % | 565.7 |
| perdida | PF-1000 | 0.111 | -0.032 | 0.634/1.080 | 98.91 | 2.24 | 95.0 % | 826.7 |
| falla | KF | 0.321 | 0.243 | 1.581/1.606 | 95.86 | 10.41 | 85.0 % | 150.9 |
| falla | PF-200 | 0.136 | -0.020 | 0.655/1.238 | 96.64 | 8.52 | 85.0 % | 560.1 |
| falla | PF-1000 | 0.130 | -0.015 | 0.635/1.103 | 96.58 | 6.55 | 77.5 % | 801.9 |

La tabla del aire ingenuo y de las posteriores originales con semillas 201–205 está en `examen_3/resultados/campana/tabla_comparacion.csv`; no combinar sus métricas con las 40 semillas como si fueran el mismo experimento. La comparación pareada de intervalos posterior/fijo/robusto para 630001–630040 está en `metricas_por_trayectoria.csv` y `diferencias_pareadas.csv`. No se detectaron fallas numéricas en las ejecuciones finales.

El predictivo robusto se forma desde la posterior como `[L−q,U+q]`; q exactos están en `parametros_congelados.json` (KF 0,5198579329; PF-200 0,2312744991; PF-1000 0,1753270362 °C). Es ampliación externa empírica, no nueva posterior ni garantía de 95 %.

No hubo excursiones verdaderas en los 160 escenarios oficiales. Omisión y demora no estimables allí. `alarmas_estres.json` contiene tres trayectorias complementarias de falla de 12 h, no escenarios oficiales. La evidencia no permite concluir que ampliar intervalos mejore la detección.
