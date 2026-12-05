# Estudio avanzado de remuestreo y puerta E3

**Decisión: conservar como configuración oficial Kalman original y PF bootstrap sistemático con Neff < N/2.** Ninguna alternativa de remuestreo cumplió el criterio gaussiano para ambos tamaños. La puerta probabilística mejoró KF, pero empeoró considerablemente PF1000 en puerta oculta y no cumplió el criterio conjunto. Se mantienen ambas como experimentos, sin alterar el estimador original.

Las decisiones y huellas se congelaron en el commit `45ae443`, antes de generar 3201–3205. `congelacion.json` distingue expresamente alternativas exploratorias no elegibles para adopción. El PF estratificado/0,75 no pasó el criterio gaussiano; se incluyó en prueba únicamente para caracterizar la generalización de la mejora observada en desarrollo. La puerta probabilística pasó los criterios de KF por separado, pero no los del conjunto. Los criterios originales no se relajaron tras mirar prueba.

## Métodos y control gaussiano

Se evaluaron sistemático, estratificado, residual multinomial y residual estratificado, con umbrales Neff/N=0,25; 0,50; 0,75. Las cuatro implementaciones mantienen propagación bootstrap, pesos acumulados y cuantiles anteriores al remuestreo. No se ordenaron partículas por Tp ni se inyectó dispersión. El residual emplea la parte determinista ⌊Nw⌋ y el resto multinomial o estratificado.

El control gaussiano exactamente conocido usa 20 trayectorias independientes 3101–3120 para N=200 y 1000; N=5000 es referencia sistemática en cinco de ellas. Cada cifra es media por trayectoria; el detalle y desviación están en `gauss_detalle.csv` y `gauss_resumen.csv`.

| Remuestreo (umbral 0,50) | N | Varianza PF/KF | RMS de media PF−KF °C | Cobertura |
|---|---:|---:|---:|---:|
| sistematico | 200 | 0.247 ± 0.064 | 0.140 | 35.8 ± 18.1 % |
| estratificado | 200 | 0.246 ± 0.112 | 0.120 | 39.3 ± 24.0 % |
| residual | 200 | 0.216 ± 0.061 | 0.127 | 40.3 ± 17.1 % |
| residual_estratificado | 200 | 0.229 ± 0.065 | 0.119 | 36.2 ± 15.4 % |
| sistematico | 1000 | 0.570 ± 0.103 | 0.091 | 59.4 ± 22.6 % |
| estratificado | 1000 | 0.636 ± 0.207 | 0.091 | 62.6 ± 19.0 % |
| residual | 1000 | 0.560 ± 0.119 | 0.111 | 62.7 ± 20.0 % |
| residual_estratificado | 1000 | 0.536 ± 0.115 | 0.095 | 57.7 ± 20.6 % |

Con N=5000, razón de varianza media 0.866, cobertura 88.4 % y RMS PF−KF 0.063 °C, en solo cinco trayectorias. KF cubrió en promedio 93,3 % de las 20 trayectorias principales. No se infiere cobertura poblacional exacta de esas cinco o veinte realizaciones.
Sobre una misma secuencia simulada de mediciones, tres réplicas independientes del PF sobre cada una de tres trayectorias dieron una desviación media de cobertura de 13,1 puntos para PF200 y 8,0 para PF1000 con sistemático/0,50. Es una descripción condicional con solo tres trayectorias y tres réplicas, no una descomposición precisa de varianza. Las diferencias entre trayectorias también son amplias.

La media de ancestros iniciales finales fue aproximadamente uno para N=200 y N=1000 en este control; eso no implica partículas actuales idénticas, que reciben Q. El Neff medio sistemático/0,50 fue 125/200 y 623/1000, con remuestreo alrededor de 27 % de los pasos. Neff actual no cuantifica por sí solo la diversidad histórica de Tp.

## Comparación en semillas independientes 3201–3205

Cada celda es **RMSE global °C / cobertura estable %**, media de cinco trayectorias. En PF se comparan baseline / estratificado 0,75 / puerta probabilística; en KF solo baseline / puerta probabilística. Todos comparten las observaciones; las diferencias de modo de puerta se indican explícitamente. El detalle incluye desviación entre trayectorias, sesgo, ancho, varianza, Neff, remuestreos, ancestros, NIS, costo, y segmentos global, estable y perturbado.

| Escenario | Método | Baseline | Estratificado 0,75 | Puerta probabilística |
|---|---|---:|---:|---:|
| nominal | KF | 0.125 / 86.5 | — | 0.125 / 86.5 |
| nominal | PF200 | 0.125 / 48.8 | 0.123 / 51.8 | 0.125 / 48.8 |
| nominal | PF1000 | 0.149 / 69.1 | 0.135 / 71.1 | 0.149 / 69.1 |
| puerta_oculta | KF | 0.492 / 35.7 | — | 0.157 / 86.7 |
| puerta_oculta | PF200 | 0.184 / 38.8 | 0.161 / 38.2 | 0.125 / 51.1 |
| puerta_oculta | PF1000 | 0.094 / 79.3 | 0.129 / 68.3 | 0.119 / 64.6 |
| perdida | KF | 0.492 / 35.7 | — | 0.155 / 86.9 |
| perdida | PF200 | 0.161 / 47.0 | 0.155 / 34.8 | 0.111 / 59.3 |
| perdida | PF1000 | 0.115 / 69.4 | 0.138 / 68.3 | 0.131 / 61.7 |
| falla | KF | 0.465 / 37.5 | — | 0.143 / 92.0 |
| falla | PF200 | 0.172 / 41.8 | 0.185 / 39.4 | 0.168 / 44.3 |
| falla | PF1000 | 0.136 / 68.0 | 0.130 / 70.2 | 0.124 / 72.4 |

En prueba, estratificado/0,75 redujo la cobertura estable de PF200 en pérdida de 47,0 a 34,8 % y la de PF1000 en puerta oculta de 79,3 a 68,3 %. La mejora conjunta de desarrollo no se sostuvo en todos los escenarios. El mayor ancho estable de todas las configuraciones fue 0,754 °C, menor de 2 °C, pero la subcobertura demuestra que ese requisito por sí solo no valida el intervalo nominal del 95 %.

## Puerta probabilística: experimento separado

La clasificación usa diferencias RTD/NTC y una transición Markov aproximada basada en espera media 7200 s y duración media 55 s. Emplea z(t) para el modo del intervalo siguiente, nunca la puerta real; durante pérdida propaga la probabilidad previa. Mezcla linealmente las matrices discretas de los modos cerrado/abierto y usa ese mismo modo para KF y PF. No añade estados ni Q/R. Es una aproximación: las diferencias comparten ruido entre instantes, la duración uniforme real no es exponencial y la incertidumbre de selección de modo no se incorpora plenamente en la covarianza. Los puntajes no se declaran calibrados.

En puerta oculta independiente, KF cambió RMSE 0,492→0,157 °C, cobertura estable 35,7→86,7 %, NIS 4,66→2,91 (tres canales) y autocorrelación RTD 0,60→0,18. Al compartir el mismo modo, PF1000 cambió 0,094→0,119 °C y cobertura estable 79,3→64,6 %, por lo que el modelo conjunto no se adopta. El Brier medio del puntaje fue 0,00245 frente a 0,00977 de la ocupación media, sin tratar los tiempos correlacionados como pruebas independientes.

Con umbral de diagnóstico 0,5 —no usado para modificar filtros— se detectaron los 36 episodios muestreados de puerta oculta, con dos episodios falsos; precisión por muestra 89,0 % y sensibilidad 83,6 %. La demora media de las medias por trayectoria fue 14,3 s. Ninguna de estas cinco semillas abrió la puerta durante los diez minutos de pérdida: ese caso sigue sin validarse.

## Auditoría de incertidumbre

P0=diag(0,01;0,01;0,01) °C² expresa una hipótesis de 0,1 °C inicial; el gemelo académico parte del nominal exacto. Q=diag(0,05²;0,005²;0,01²) °C² es por paso discreto de 10 s, no por segundo. R=diag(0,153²;0,353²;0,266²) °C².

Los 800 ensayos de baños independientes de E2 dieron RMSE agregado RTD 0,280→0,154 °C y NTC 0,410→0,354 °C tras calibración. Cada baño comparte entre sensores su error de referencia normal con σ=0,05 °C; ese error común no es ruido blanco independiente de cada lectura. En las cinco trayectorias de desarrollo, las correlaciones instantáneas centradas entre sensores no superaron |0,011|; cinco trayectorias no permiten estimar con precisión correlaciones sistemáticas de calibración. El sesgo de pared uniforme ±0,3 °C permanece por trayectoria, varianza 0,03 °C²: no es ruido blanco independiente por muestra. Los residuos de transición de aire con puerta oculta tuvieron desviación 0,107 °C/paso y autocorrelación lag 1 de 0,610; Q blanco no reproduce exactamente la persistencia de puerta y parámetros. No se cambiaron P0/Q/R para forzar cobertura.

Los tiempos son aproximados y dependen de concurrencia y de los bloques medidos. En puerta oculta se obtuvieron alrededor de 767→1021 µs/muestra para el experimento de KF original→probabilístico; PF baseline fue aproximadamente 663 y 951 µs/muestra para 200 y 1000, medido en bloques de PF. Estas mediciones no equivalen a una garantía de tiempo real y los bloques no son idénticos entre KF y PF.

## Reproducción

Desde la raíz, con Python, NumPy, SciPy y Matplotlib, `python examen_3/verificar_remuestreo_avanzado.py`, `python examen_3/verificar_puerta_probabilistica.py` y `python examen_3/verificar_estudio_remuestreo.py` comprueban los resultados guardados. Para regenerar el control, asignar `$env:REMUESTREO_SEEDS = (3101..3120) -join ','` y ejecutar `python examen_3/gauss_remuestreo_avanzado.py` seguido de `python examen_3/seleccionar_remuestreo_avanzado.py`. Los escenarios del gemelo se regeneran con `simulador.py --seed N --out <directorio>` y se evalúan mediante los scripts `evaluar_remuestreo_gemelo.py`, `evaluar_puerta_probabilistica.py` y `evaluar_puerta_prob_pf.py`; las variables de entorno y semillas constan en sus cabeceras y en los archivos de configuración. Los tiempos dependen del equipo. Las semillas 3201–3205 ya están reveladas y no sirven para seleccionar cambios futuros.

## Pruebas, archivos y límites

La auditoría comprueba descendientes esperados y casos extremos de los cuatro remuestreos, cálculo antes del remuestreo, prefijos causales, aislamiento de verdad, mediciones ausentes, 485 ensayos gaussianos, 480 registros independientes, límites de Neff y huellas congeladas. Las 13 verificaciones ejecutadas están en `pruebas_finales.log`. Al reforzar la prueba de pérdida se detectó una aserción incorrecta del test: Neff se registra antes del remuestreo y, si este ocurrió en la muestra previa, los pesos ya se reiniciaron antes de la siguiente predicción. Se corrigió la expectativa del test y la prueba volvió a aprobar; no se cambió el filtro. No hubo fallas numéricas registradas.

Las figuras `comparacion_remuestreo.png` y `cobertura_independiente.png` muestran las comparaciones; sus barras de error representan desviación entre trayectorias y no intervalos de confianza. Los CSV conservan métricas por trayectoria, escenarios y segmentos. El repositorio mantiene código y resultados previos; en esa etapa no se había publicado ni alterado el baseline; el repositorio se publicó posteriormente. Los datos físicos de prueba son simulados y regenerables; no constituyen validación de un congelador real.

Para futuras modificaciones se necesitan semillas nuevas: 3101–3120 y 3201–3205 ya fueron examinadas. La variabilidad con 200/1000 partículas y la incertidumbre del modo/sesgos permanecen como limitaciones para el examen.
