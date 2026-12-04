# Balance cobertura–ancho E3

**Resultado:** una ampliación predictiva externa fijada antes de prueba aprovechó el margen de ancho y elevó de forma clara la cobertura empírica. La media estable sobre los cuatro escenarios y 20 trayectorias fue 94,6 % para KF, 93,8 % para PF200 y 93,1 % para PF1000 con el ajuste dirigido al 95 %. Ningún ancho estable observado superó 2 °C. Estas cifras se aproximan a la meta, pero no prueban cobertura general ni la cumplen en todos los escenarios.

Se mantienen los posteriores originales y se presenta la ampliación **como intervalo predictivo adicional**, no como covarianza de Kalman ni posterior del PF. El candidato físico de puerta probabilística sigue separado y no se adopta automáticamente. El modelo térmico y las matrices P0/Q/R no se modificaron.

## Diseño y trazabilidad

El protocolo `PROTOCOLO_BALANCE_INTERVALOS.md` fijó desarrollo 501–505, calibración 460001–460030 y prueba 470001–470020. Las 30 y 20 trayectorias son unidades independientes de simulación; las cuatro condiciones de una semilla están emparejadas. Los parámetros y las huellas del código quedaron registrados en `parametros_calibrados.json` y el commit `f564773` antes de generar la prueba. Los filtros reciben solamente observaciones. La verdad de Tp se utiliza después, para calibración y evaluación offline. Los lotes E2 se verificaron contra una simulación individual y se comprobó que alterar Tp no cambia las entradas.

Para cada método, el score es max(lo−Tp,Tp−hi,0). Se ponderó por igual cada pareja trayectoria–escenario, y se fijó un q por método y nivel usando solo muestras estables de las 30 trayectorias. Se aplica [lo−q,hi+q] en todos los escenarios, sin consultar la puerta ni la verdad. No se trunca el ancho. Estable significa únicamente puerta cerrada durante ≥600 s; no garantiza equilibrio térmico durante la falla.

| Método | q para 85 % (°C) | q para 90 % (°C) | q para 95 % (°C) |
|---|---:|---:|---:|
| KF | 0.170 | 0.252 | 0.381 |
| PF200 | 0.108 | 0.141 | 0.194 |
| PF1000 | 0.063 | 0.093 | 0.144 |

Estos q son valores aditivos por extremo, no anchos totales. La calibración estima una distribución empírica promedio; no es conformal y no ofrece garantía finita ni cobertura condicional por escenario o trayectoria.

## Prueba independiente: compromiso cobertura–ancho

Cada semilla aporta el promedio de sus cuatro escenarios; las cifras son medias de 20 trayectorias. Los IC bootstrap se calculan remuestreando semillas completas y son aproximados. Las cotas Hoeffding para proporciones acotadas están en `global_resumen.csv`; son conservadoras, por comparación individual y dependen de que las trayectorias simuladas sean independientes e idénticamente distribuidas.

| Método | Intervalo | Cobertura estable | IC bootstrap 95 % | Ancho medio °C |
|---|---|---:|---:|---:|
| KF | baseline | 65.7 % | 54.6–75.7 % | 0.542 |
| KF | fisico | 78.5 % | 67.7–87.8 % | 0.542 |
| KF | predictivo85 | 83.4 % | 74.2–91.1 % | 0.882 |
| KF | predictivo90 | 89.7 % | 82.6–95.6 % | 1.045 |
| KF | predictivo95 | 94.6 % | 90.6–97.9 % | 1.304 |
| PF200 | baseline | 46.3 % | 39.4–52.9 % | 0.187 |
| PF200 | fisico | 50.3 % | 44.6–55.9 % | 0.187 |
| PF200 | predictivo85 | 81.9 % | 76.5–87.0 % | 0.402 |
| PF200 | predictivo90 | 87.6 % | 83.4–91.4 % | 0.468 |
| PF200 | predictivo95 | 93.8 % | 91.6–95.9 % | 0.574 |
| PF1000 | baseline | 63.0 % | 54.7–71.1 % | 0.290 |
| PF1000 | fisico | 64.5 % | 58.2–71.0 % | 0.291 |
| PF1000 | predictivo85 | 80.1 % | 73.9–85.6 % | 0.415 |
| PF1000 | predictivo90 | 86.0 % | 80.8–90.4 % | 0.475 |
| PF1000 | predictivo95 | 93.1 % | 90.2–95.7 % | 0.577 |

El objetivo predictivo 95 % se acercó a ese valor en promedio, sin llegar a él en algunos escenarios: por ejemplo, PF200 bajo falla obtuvo 88,5 % de cobertura estable (IC bootstrap 82,4–94,5 %); KF puerta oculta obtuvo 93,4 % (88,3–97,5 %). En prueba, el ancho estable máximo de predictivo95 fue 1,328 °C para KF, 0,957 °C para PF200 y 1,127 °C para PF1000, y la proporción estable con ancho ≤2 °C fue 100 % en esta muestra. No se recortaron intervalos. El RMSE y el sesgo de la estimación central no cambian con la ampliación.

Si todos los valores de cobertura por trayectoria son iguales —por ejemplo 100 %— el bootstrap percentil puede devolver [100 %,100 %]; esa degeneración **no demuestra certeza**. El archivo `incertidumbre_coberturas.csv` la marca y da cotas conservadoras de Hoeffding: para 20 unidades independientes el radio es aproximadamente 30,4 puntos. Las cotas no son simultáneas ni constituyen validación física.

## Ancho fijo retrospectivo requerido

Valores descriptivos en las 20 trayectorias de prueba para intervalos simétricos de ancho fijo centrados en la estimación baseline. Se calcularon después de congelar y no se utilizan para reajustar el predictor. La columna normal es una aproximación que usa sesgo y desviación empíricos; no se presume normalidad.

| Escenario | Método | 85 % °C | 90 % °C | 95 % °C | Normal 95 % °C |
|---|---|---:|---:|---:|---:|
| nominal | KF | 0.643 | 0.701 | 0.789 | 0.820 |
| nominal | PF200 | 0.364 | 0.409 | 0.508 | 0.502 |
| nominal | PF1000 | 0.420 | 0.482 | 0.593 | 0.563 |
| puerta_oculta | KF | 0.995 | 1.197 | 1.398 | 1.283 |
| puerta_oculta | PF200 | 0.448 | 0.521 | 0.601 | 0.587 |
| puerta_oculta | PF1000 | 0.483 | 0.547 | 0.620 | 0.638 |
| perdida | KF | 0.991 | 1.192 | 1.398 | 1.277 |
| perdida | PF200 | 0.409 | 0.466 | 0.534 | 0.543 |
| perdida | PF1000 | 0.453 | 0.542 | 0.678 | 0.637 |
| falla | KF | 1.049 | 1.235 | 1.462 | 1.326 |
| falla | PF200 | 0.522 | 0.595 | 0.672 | 0.675 |
| falla | PF1000 | 0.425 | 0.472 | 0.589 | 0.572 |

Todos los anchos retrospectivos del cuadro son menores de 2 °C en esta prueba; no son una garantía prospectiva. En desarrollo KF con puerta oculta necesitó aproximadamente 2,137 °C para el 95 % empírico frente a 1,398 °C en esta prueba, lo que ilustra la variación entre conjuntos. El error de Tp tiene dependencia temporal fuerte: en desarrollo la autocorrelación lag 1 en operación estable fue aproximadamente 0,9999 para KF con puerta oculta. La comparación empírica y normal también difiere (1,398 frente a 1,283 °C en ese escenario de prueba).

La frontera `frontera_cobertura_ancho.png` muestra coberturas para anchos simétricos fijos entre 0,2 y 2 °C; es descriptiva y no un intervalo posterior calibrado. A W=2 °C, la cobertura estable observada fue 100 % en la mayoría de las combinaciones y 99,83 % para KF baseline con falla. No se eligieron q con esos resultados ni se asegura su generalización.

## Alarmas

En los cuatro escenarios oficiales de estas 20 semillas no hubo excursiones verdaderas, falsas confirmaciones ni muestras indeterminadas para las configuraciones analizadas. Por tanto, omisiones y demoras ante una excursión no son estimables con esa campaña; cero no significa riesgo nulo.

Se reutilizó únicamente como **diagnóstico complementario no oficial y previamente examinado** el estrés 909, con falla de 12 h, sin usarlo para ajustar q. Para predictivo95 frente al intervalo original: KF redujo omisiones de 26 a 0 muestras, pero la demora de confirmación pasó de 2070 a 3300 s; PF200 de 147 a 89 y de 2160 a 2790 s; PF1000 de 120 a 75 y de 2200 a 2800 s. Son resultados de una sola trayectoria, con cambios en la clasificación indeterminada, no tasas generales. `estres_909_alarmas.json` conserva todas las categorías.

## Comparación física, límites y pruebas

El candidato físico usa la clasificación causal probabilística de puerta evaluada previamente; mejora la representación media de perturbaciones, pero su mezcla no incluye plenamente la varianza de incertidumbre de modo y no se presenta como solución validada. En promedio estable la cobertura de KF pasó 65,7→78,5 %, frente a 94,6 % con la ampliación predictiva95 del baseline. No se suman esas diferencias como si fueran contribuciones independientes. Los sesgos instrumentales persistentes y la variación térmica siguen parcialmente fuera de Q/R blancos.

Los tiempos por muestra son aproximados, medidos con procesos concurrentes y bloques internos distintos; el detalle incluye `costo_us`. El ajuste posterior añade una suma/resta vectorial y no cambia el estimador. Las pruebas y sus incidencias están en `pruebas_desarrollo.log` y `pruebas_finales.log`: el primer test corrigió una expectativa errónea de cuantil y una colisión de nombres de módulos en el propio test; ningún modelo fue alterado.

Archivos principales: `prueba_detalle.csv` y `prueba_resumen.csv` incluyen RMSE, sesgo, cobertura, anchos medio/p95/máximo, proporción ≤2 °C, alarmas y costo por trayectoria y segmento; `global_resumen.csv`, `incertidumbre_coberturas.csv`, `ancho_requerido_prueba.csv`, `frontera_resumen.csv` y `alarmas_prueba.json` conservan los resultados agregados. Las gráficas son descriptivas y los intervalos de error son bootstrap agrupados.

Los lotes y las series filtradas `.npz` permanecen en el espacio de trabajo sin seguimiento por su tamaño; pueden regenerarse con `generar_balance_intervalos.py` y `filtrar_balance_intervalos.py`, usando las fases y semillas del protocolo. Las tablas, los parámetros congelados, gráficos y pruebas sí se versionan. `verificar_balance_intervalos.py` y `verificar_analisis_balance.py` requieren esos `.npz` o su regeneración. Recalcular los mismos resultados no convierte la muestra en una prueba ciega ni autoriza reajustar q.

Las 20 semillas de prueba ya se examinaron y no son válidas como prueba ciega de un ajuste posterior. Todas las temperaturas y mediciones son simuladas, sin validación física del congelador. Se recomienda conservar el baseline como posterior, y ofrecer predictivo95 como capa experimental externa con la incertidumbre y las limitaciones indicadas; no declarar demostrada la meta completa.
