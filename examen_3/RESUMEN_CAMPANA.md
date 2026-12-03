# E3: diagnóstico y campaña comparativa

**Estado: campaña ejecutada; intervalos de incertidumbre no validados.** La prueba gaussiana y la campaña muestran subcobertura importante para PF200 y PF1000; también hay subcobertura de KF con el gemelo. No debe interpretarse el cumplimiento de ancho como cumplimiento de cobertura.

## Diagnóstico previo a prueba

Los percentiles del PF se calculan con pesos normalizados antes del remuestreo; KF usa media ±1,96√Ppp; ambos propagan Q una vez por intervalo de 10 s, con unidades °C² por paso. Se verificaron pesos, Neff, remuestreo sistemático, canales ausentes, PSD y reproducción. No se encontró un error aritmético demostrado que explique por sí solo la subcobertura.

Se detectó pérdida de diversidad: en un modelo lineal gaussiano independiente con Q y R consistentes, puerta conocida y seis trayectorias de 600 muestras, con la nueva P0, la cobertura conjunta por muestra fue KF 95,11 %, PF200 59,08 %, PF1000 73,31 % y PF5000 93,61 %. El ancho PF/KF medio fue 0,497, 0,766 y 0,933 respectivamente; RMSE de diferencia PF−KF 0,0717, 0,0662 y 0,0253 °C. Las muestras temporales de cada trayectoria están correlacionadas: estos porcentajes no representan 3600 trayectorias independientes. La tendencia apoya la hipótesis de empobrecimiento, pero la prueba **no es satisfactoria para validar PF200 ni PF1000**.

En el gemelo, la ecuación usada por los filtros mantiene la puerta y la potencia constantes entre muestras; los parámetros térmicos reales difieren de los nominales y existen sesgos de medición persistentes y correlaciones. Como ejemplo diagnóstico de desarrollo 101, el residuo de modelo de aire tuvo desviación 0,069 °C por paso en nominal y 0,104 °C en puerta oculta, frente a σQ=0,05 °C. En puerta oculta su correlación de primer retardo fue 0,607. Para prueba, el NIS medio de KF fue 2,64 en nominal y 4,08 en puerta oculta, con 3 grados de libertad por muestra; la autocorrelación de innovación RTD fue 0,061 y 0,553 respectivamente. No son pruebas formales independientes debido a correlaciones y cinco trayectorias, pero evidencian desajuste; no prueban que una sola fuente sea responsable.

Se redujo P0 de diag(1,1,1) a diag(0,01,0,01,0,01) °C² porque el enunciado fija las tres temperaturas iniciales; se conserva 0,1 °C de desviación como hipótesis. No se modificaron Q ni R y no se consultaron semillas de prueba para fijar la configuración. En desarrollo 101 nominal, cobertura PF200 pasó de 0,42 % a 58,23 %, ancho de 0,233 a 0,231 °C y RMSE de 0,468 a 0,124 °C. El cambio mejora ese caso pero **no valida** sus intervalos. Evidencia anterior y actual en `diagnostico_p0.log`, `consistencia_p0_anterior.json` y `consistencia_gaussiana.json`.

## Diseño y resultados

Configuración fijada antes de prueba en `DISENO_CAMPANA.md` y commit 7304872. Se procesaron cuatro escenarios × cinco semillas de desarrollo (101–105) y cinco de prueba (201–205), con KF, PF200 y PF1000 sobre los mismos observables y RTD individual como aproximación ingenua de Tp. Esta última mide aire, una magnitud distinta, y no dispone de intervalo de Tp ni alarmas defendibles. La verdad se lee después de guardar las estimaciones y solamente para evaluar; puerta real se usa para determinar estabilidad solo en esa etapa.

La tabla única `resultados/campana/tabla_comparacion.csv` contiene ambos grupos, los cuatro escenarios y métodos: sesgo, RMSE, ancho, cobertura, proporción de ancho estable ≤2 °C, tiempos, fallas, alarmas y diagnósticos. Sus coberturas agrupan muestras temporales de cinco trayectorias, no son 21605 ensayos independientes.

### Prueba: resultados agregados

| Escenario | Método | RMSE (°C) | Sesgo (°C) | Ancho 95 % (°C) | Cobertura | Estables con ancho ≤2 °C |
|---|---|---:|---:|---:|---:|---:|
| Nominal | KF | 0,201 | -0,064 | 0,539 | 76,8 % | 100 % |
| Nominal | PF200 | 0,183 | -0,091 | 0,191 | 46,3 % | 100 % |
| Nominal | PF1000 | 0,190 | -0,043 | 0,290 | 57,3 % | 100 % |
| Nominal | Aire RTD | 0,685 | 0,044 | — | — | — |
| Puerta oculta | KF | 0,281 | 0,208 | 0,539 | 64,1 % | 100 % |
| Puerta oculta | PF200 | 0,237 | -0,105 | 0,181 | 15,3 % | 100 % |
| Puerta oculta | PF1000 | 0,143 | -0,057 | 0,248 | 55,3 % | 100 % |
| Puerta oculta | Aire RTD | 0,685 | 0,044 | — | — | — |
| Pérdida | KF | 0,283 | 0,210 | 0,539 | 63,6 % | 100 % |
| Pérdida | PF200 | 0,235 | -0,108 | 0,186 | 17,1 % | 100 % |
| Pérdida | PF1000 | 0,154 | -0,086 | 0,255 | 55,2 % | 100 % |
| Pérdida | Aire RTD | 0,686 | 0,045 | — | — | — |
| Falla | KF | 0,253 | 0,177 | 0,539 | 68,1 % | 100 % |
| Falla | PF200 | 0,217 | -0,058 | 0,181 | 25,7 % | 100 % |
| Falla | PF1000 | 0,168 | -0,091 | 0,245 | 51,3 % | 100 % |
| Falla | Aire RTD | 2,548 | 0,332 | — | — | — |

En desarrollo, la cobertura nominal fue KF 93,8 %, PF200 45,0 % y PF1000 65,1 %; con puerta oculta fue 41,2 %, 37,4 % y 71,8 %, respectivamente. La diferencia con prueba refuerza la necesidad de más trayectorias independientes y de investigar sesgos de modelo, no de ajustar con prueba. Pérdida y falla también ocultan la puerta según el simulador oficial; la pérdida no se compara con idéntica puerta conocida.

En prueba nominal, el Neff medio fue 124,9/200 y 624,0/1000; hubo 5792 y 5856 remuestreos respectivamente sobre 21605 muestras. Un Neff instantáneo moderado no asegura diversidad de antepasados ni cobertura correcta de Tp. Tiempos medios aproximados del núcleo en prueba: KF 94–98 µs/muestra, PF200 359–374 y PF1000 524–531; medidos por bloques con reloj de pared y en esta máquina, excluyen I/O y parte del trabajo común. Tiempo de la línea ingenua no se midió.

## Alarmas y validación

El criterio y denominadores están en `DISENO_CAMPANA.md`. En los escenarios y semillas de prueba no hubo excursiones verdaderas, falsas alarmas confirmadas ni muestras indeterminadas; se registraron cero omisiones por conteo, pero su **tasa** y la demora de detección no son estimables sin episodios verdaderos. Esto no prueba buen desempeño de alarma en excursiones. La ausencia de excursiones en cinco trayectorias no prueba que su probabilidad sea cero.

Las 40 ejecuciones tienen estados finitos, pesos normalizados, covarianzas PSD dentro de tolerancia y cero fallas numéricas. Se comprobaron los cuatro escenarios, 60 muestras ausentes en pérdida, intervalos ordenados, remuestreos y reproducibilidad en una ventana. Autovalor mínimo de P: 0,002417697; error máximo de suma de pesos 9,53×10⁻¹⁴. También se probaron escenarios sintéticos de alarma, omisión, indeterminación y demoras. Informes `verificacion_completa.log`, `pruebas_metricas.log` y `innovaciones.json`.

Los resultados finales no respaldan declarar calibrada la incertidumbre de KF ni PF. Debe investigarse el empobrecimiento en un caso controlado, la propagación de incertidumbre de parámetros fijos y de sesgos correlacionados, y el modo de puerta. Cualquier cambio posterior requiere volver a separar desarrollo y prueba: no se debe adaptar la configuración a estos resultados de prueba. Faltan evaluación de alarmas con excursiones, rúbrica y entregables académicos; no se redactó informe definitivo.
