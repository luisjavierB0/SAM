# Optimización final de incertidumbre E3

**Decisión: no adoptar el candidato; se conserva la configuración original.** La regla de aceptación se congeló antes de 401–405 y falló para PF200 en el escenario falla. No se ajustaron parámetros tras observar la prueba. Las cinco trayectorias son las unidades independientes; las muestras temporales de cada trayectoria están correlacionadas.

## Diagnóstico y matemáticas

Las pruebas de inicialización, F/Bd, Q por paso de 10 s, verosimilitud gaussiana, normalización logarítmica, percentiles ponderados antes del remuestreo, Neff<N/2 y remuestreo sistemático pasaron. La telemetría añadida para diagnóstico no altera la salida. No se identificó un defecto matemático demostrado que explique toda la subcobertura.

En el sistema lineal gaussiano conocido de 4321 muestras, para 101–105 la varianza ponderada media de Tp del PF200 y PF1000 fue aproximadamente 0,216 y 0,532 veces la de KF. En las cinco realizaciones ambos terminaron con un único ancestro inicial; con 5000 partículas se obtuvo 0,863 en una realización. Las perturbaciones de Q generan partículas distintas, por lo que un ancestro inicial no significa estados actuales idénticos. La varianza y la comparación con KF evidencian pérdida de representación de incertidumbre, sin demostrar que la genealogía sea la única causa.

Con datos de desarrollo, la correlación residual instantánea máxima entre canales, tras centrar cada trayectoria, fue 0,0138. Las medias fijas por trayectoria muestran correlaciones que no pueden estimarse con precisión a partir de solo cinco realizaciones ni representarse correctamente como ruido blanco R. No se cambió R. La incertidumbre de parámetros térmicos y sesgos fijos es persistente; no se equiparó a ruido blanco.

Para puerta oculta, la ocupación media p=55/7255 procede de la tasa y duración de la separata. La varianza adicional de puerta de 0,0063613185 °C² por 10 s se estimó comparando, en desarrollo, la contribución puerta conocida–cerrada para un mismo estado; no es la varianza total de parámetros inciertos. Q blanco es solo una aproximación marginal: el efecto real de puertas tiene persistencia. El candidato no accede a eventos ocultos verdaderos.

## Parámetros

| Elemento | Original y definitivo | Candidato evaluado, no adoptado |
|---|---|---|
| P0 (°C²) | diag(0,01; 0,01; 0,01) | Igual |
| Q por 10 s (°C²) | diag(0,0025; 0,000025; 0,0001) | Igual con puerta conocida; Qaa=0,0088613185 si está oculta |
| R (°C²) | diag(0,023409; 0,124609; 0,070756) | Igual |
| Modelo de puerta oculta | Cerrada nominal | Ocupación media 0,0075809786 |

La versión original sigue vigente por defecto. La candidata existe únicamente para reproducir el experimento con `--modelo media_y_q`. El código y configuración se congelaron en el commit `ef57aa6` antes de generar las semillas 401–405.

## Desarrollo 101–105

Las celdas son **original → candidato**; RMSE y cobertura son medias por trayectoria. Cobertura estable se evalúa con puerta cerrada al menos 600 s. La [tabla completa](resultados/optimizacion/tabla_comparacion_optimizada.csv) incluye sesgo, ancho, cobertura global y estable, desviación, mínimos/máximos entre trayectorias, NIS, innovaciones, Neff, remuestreos, tiempo y fallas.

| Escenario | Método | RMSE global °C | Cobertura global | Cobertura estable | Ancho estable °C |
|---|---|---:|---:|---:|---:|
| nominal | KF | 0.128 → 0.128 | 93.8 → 93.8 % | 93.2 → 93.2 % | 0.541 → 0.541 |
| nominal | PF200 | 0.129 → 0.129 | 44.7 → 44.7 % | 46.1 → 46.1 % | 0.194 → 0.194 |
| nominal | PF1000 | 0.132 → 0.132 | 64.9 → 64.9 % | 65.4 → 65.4 % | 0.304 → 0.304 |
| puerta_oculta | KF | 0.379 → 0.070 | 41.2 → 100.0 % | 41.8 → 100.0 % | 0.541 → 0.565 |
| puerta_oculta | PF200 | 0.149 → 0.132 | 37.0 → 45.8 % | 38.1 → 47.2 % | 0.188 → 0.179 |
| puerta_oculta | PF1000 | 0.100 → 0.096 | 71.7 → 78.3 % | 75.7 → 82.8 % | 0.298 → 0.311 |
| perdida | KF | 0.378 → 0.069 | 41.3 → 100.0 % | 41.8 → 100.0 % | 0.541 → 0.565 |
| perdida | PF200 | 0.135 → 0.151 | 43.3 → 49.9 % | 44.7 → 51.7 % | 0.185 → 0.185 |
| perdida | PF1000 | 0.114 → 0.113 | 66.1 → 74.3 % | 70.3 → 78.6 % | 0.303 → 0.305 |
| falla | KF | 0.374 → 0.067 | 42.8 → 100.0 % | 43.4 → 100.0 % | 0.541 → 0.565 |
| falla | PF200 | 0.154 → 0.127 | 39.7 → 50.3 % | 41.3 → 52.3 % | 0.187 → 0.178 |
| falla | PF1000 | 0.122 → 0.104 | 65.8 → 76.1 % | 69.7 → 80.9 % | 0.289 → 0.311 |

## Prueba independiente 401–405

Las celdas son **original → candidato**; RMSE y cobertura son medias por trayectoria. Cobertura estable se evalúa con puerta cerrada al menos 600 s. La [tabla completa](resultados/optimizacion/tabla_comparacion_optimizada.csv) incluye sesgo, ancho, cobertura global y estable, desviación, mínimos/máximos entre trayectorias, NIS, innovaciones, Neff, remuestreos, tiempo y fallas.

| Escenario | Método | RMSE global °C | Cobertura global | Cobertura estable | Ancho estable °C |
|---|---|---:|---:|---:|---:|
| nominal | KF | 0.180 → 0.180 | 77.7 → 77.7 % | 77.2 → 77.2 % | 0.542 → 0.542 |
| nominal | PF200 | 0.174 → 0.174 | 36.1 → 36.1 % | 36.3 → 36.3 % | 0.189 → 0.189 |
| nominal | PF1000 | 0.146 → 0.146 | 69.8 → 69.8 % | 72.2 → 72.2 % | 0.283 → 0.283 |
| puerta_oculta | KF | 0.425 → 0.063 | 32.7 → 100.0 % | 33.3 → 100.0 % | 0.542 → 0.566 |
| puerta_oculta | PF200 | 0.154 → 0.112 | 31.4 → 50.1 % | 34.1 → 54.5 % | 0.177 → 0.185 |
| puerta_oculta | PF1000 | 0.180 → 0.117 | 44.0 → 65.6 % | 47.8 → 69.9 % | 0.256 → 0.280 |
| perdida | KF | 0.427 → 0.063 | 32.7 → 100.0 % | 33.3 → 100.0 % | 0.542 → 0.566 |
| perdida | PF200 | 0.172 → 0.128 | 32.2 → 41.5 % | 34.4 → 45.2 % | 0.182 → 0.182 |
| perdida | PF1000 | 0.208 → 0.116 | 41.2 → 70.0 % | 44.9 → 74.5 % | 0.266 → 0.286 |
| falla | KF | 0.376 → 0.059 | 39.1 → 100.0 % | 39.9 → 100.0 % | 0.542 → 0.566 |
| falla | PF200 | 0.120 → 0.160 | 50.3 → 30.1 % | 54.7 → 32.2 % | 0.192 → 0.181 |
| falla | PF1000 | 0.168 → 0.116 | 52.3 → 66.5 % | 57.3 → 71.9 % | 0.282 → 0.285 |

## Por qué no se adopta

El criterio [definido antes de prueba](PROTOCOLO_OPTIMIZACION.md) exigía, para cada método, mejora media de cobertura estable en los tres escenarios ocultos, ninguna pérdida superior a cinco puntos porcentuales en un escenario, RMSE medio no peor en más de 10 %, anchos estables ≤2 °C y ausencia de fallas. La [decisión automática](resultados/optimizacion/criterio_adopcion.json) indica que KF y PF1000 cumplen esa regla, pero PF200 no: en falla su cobertura estable cae 54,7 % → 32,2 % (−22,5 puntos) y su RMSE estable aumenta 0,116 → 0,159 °C. El promedio de cobertura de PF200 en escenarios ocultos mejora, pero esa pérdida individual impide adoptar la versión conjunta.

Para KF, el NIS global en puerta oculta cambió en desarrollo de 3,899 a 2,795; la autocorrelación de innovación RTD de 0,493 a 0,235. El modo medio redujo sesgo por separado; Q aislada cambió la ganancia y el NIS. Las pruebas de componentes están en `diagnostico_kf_candidatos.csv` y `candidatos_pf_puerta_oculta.csv`. Esto apoya la explicación, pero no convierte el modelo blanco en una representación exacta de sesgos y puertas persistentes.

En las cinco semillas independientes, nominal es exactamente igual entre configuraciones. Las coberturas estables de la versión vigente son 77,2 / 33,3 / 33,3 / 39,9 % para KF, 36,3 / 34,1 / 34,4 / 54,7 % para PF200 y 72,2 / 47,8 / 44,9 / 57,3 % para PF1000, en orden nominal, puerta oculta, pérdida y falla. Todos los anchos estables fueron ≤2 °C, pero la cobertura está claramente por debajo de la nominal de 95 % en varios casos. No se puede declarar alcanzada la meta metrológica; cinco trayectorias no permiten exigir 95 % individual ni inferir precisión poblacional exacta.

## Pruebas y costos

Las trece pruebas originales y nuevas previas al congelamiento pasaron sin modificarlas. La verificación independiente comprobó 40 ejecuciones emparejadas, reproducibilidad, separación de observables, ausencia de mediciones, PSD, Neff y pesos; no hubo fallas numéricas. Los tiempos son aproximados, medidos en esta máquina para los bloques internos y excluyen E/S y parte del trabajo compartido; se incluyen por trayectoria y agregados en la tabla. `pruebas_regresion.log` y `pruebas_finales.log` conservan los resultados.

Los valores puntuales no corresponden a hardware ni prueban cobertura fuera de estas simulaciones. No se modificaron los datos verdaderos, no se usaron para actualizar filtros y no se realizaron ajustes posteriores al conjunto 401–405. La prueba de estrés y los resultados anteriores permanecen separados.
