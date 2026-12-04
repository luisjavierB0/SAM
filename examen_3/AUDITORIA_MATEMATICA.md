# Auditoría matemática y estadística E3

Configuración vigente `02caa94`, rama `examen-3`. No se modificaron los estimadores. Todas las cifras nuevas proceden exclusivamente de las semillas de desarrollo 101–105; son medias por trayectoria, no muestras temporales independientes. No se han utilizado semillas nuevas de prueba porque ningún candidato se seleccionó.

## Comprobación controlada

`consistencia.crear` genera 4321 observaciones por trayectoria de un sistema lineal gaussiano exactamente consistente con F, Bd, x0, P0, Q y R de los filtros. Cada pareja PF original/variante utiliza la misma secuencia de observaciones. La variante permuta las partículas antes del remuestreo sistemático; la permutación consume números aleatorios adicionales, de modo que no son las mismas perturbaciones PF: la comparación es descriptiva y cinco realizaciones dan incertidumbre considerable. Se calcula media, varianza y cuantiles ponderados antes de remuestrear. Los resultados detallados y la desviación entre trayectorias están en `resultados/auditoria_matematica/{comparacion,resumen}.csv`.

La prueba independiente `verificar_auditoria_matematica.py` reconstruye a mano 40 pasos (propagación, verosimilitud diagonal, normalización, medias, cuantiles, Neff y orden de remuestreo); verifica además con 20 000 remuestreos que la esperanza de descendientes es Nw. Las verificaciones previas comprueban semigrupo de discretización, Q por paso, inicialización, implementación de Joseph y ausencia de filtración de verdad.

En el ensayo gaussiano original, la varianza posterior media de KF es 0,0190 °C²; el PF200 representa 0,0039 y el PF1000 0,0099 °C². No es un fallo general de propagación o verosimilitud: en los primeros 61 pasos las varianzas PF/KF son 0,0091/0,0104 y 0,0105/0,0104; en los últimos 600 son 0,0031/0,0209 y 0,0109/0,0209. Los ancestros iniciales son uno al final, pero Q produce nuevos estados: genealogía unitaria no implica partículas idénticas ni demuestra por sí sola la causa. El Neff medio ~125/200 y ~622/1000 solo mide concentración de pesos del instante y no diversidad en Tp. Los remuestreos medios son 1158 y 1179 por trayectoria.

La sensibilidad `sensibilidad_pf_auditoria.py` modifica **el generador gaussiano y el filtro juntos**, solo para una prueba controlada de la semilla 101. Multiplicar Qpp por 100 aumenta la razón varianza PF/KF de 0,146 a 0,587 (200), y de 0,594 a 0,926 (1000), con Neff similar. Esto apoya que baja movilidad de Tp y selección repetida reducen la representación de la posterior; una sola trayectoria no cuantifica un efecto poblacional. No justifica modificar Q del gemelo.

## Antes/después del candidato diagnóstico

Promedio de las cinco trayectorias completas; cobertura expresada en porcentaje, varianza en °C² y ancho/RMSE en °C. La variante NO se adoptó.

| Datos | PF | RMSE original → variante | Cobertura original → variante | Ancho original → variante | Varianza posterior original → variante |
|---|---:|---:|---:|---:|---:|
| Gaussiano | 200 | 0,207 → 0,164 | 37,5 → 43,1 | 0,209 → 0,214 | 0,0039 → 0,0042 |
| Gaussiano | 1000 | 0,193 → 0,173 | 62,0 → 64,1 | 0,359 → 0,382 | 0,0099 → 0,0131 |
| Gemelo nominal | 200 | 0,096 → 0,116 | 63,4 → 52,4 | 0,192 → 0,179 | 0,0032 → 0,0027 |
| Gemelo nominal | 1000 | 0,109 → 0,150 | 74,3 → 63,1 | 0,299 → 0,302 | 0,0072 → 0,0074 |
| Gemelo puerta oculta | 200 | 0,117 → 0,106 | 60,2 → 58,7 | 0,180 → 0,174 | 0,0030 → 0,0027 |
| Gemelo puerta oculta | 1000 | 0,108 → 0,111 | 72,3 → 67,1 | 0,277 → 0,269 | 0,0063 → 0,0065 |

Estos resultados usan semillas PF 5101–5105, distintas de las campañas publicadas previamente, y no deben mezclarse con sus tablas. La desviación estándar de la cobertura entre trayectorias nominales es 16,3 y 27,1 puntos para PF200/PF1000 originales, respectivamente. La permutación no demuestra una mejora robusta y deteriora las métricas nominales: se rechaza sin evaluación independiente.

## Modelo de incertidumbre

* P0=diag(0,01; 0,01; 0,01) °C² representa una desviación inicial supuesta de 0,1 °C; las cinco verdades iniciales del gemelo son exactamente nominales. Esa hipótesis es conservadora para este generador, pero no se verificó en un congelador físico.
* Q=diag(0,0025; 0,000025; 0,0001) °C² por 10 s es una aproximación blanca. El residuo de transición del gemelo con puerta conocida tiene desviaciones (0,0645; 0,0000225; 0,000893) °C por paso y autocorrelaciones (0,027; 0,660; 0,994). Con puerta oculta, la primera desviación sube a 0,0913 °C y su autocorrelación a 0,543. Los parámetros térmicos fijos por trayectoria y las puertas persistentes no equivalen a ruido blanco independiente.
* R=diag(0,023409; 0,124609; 0,070756) °C². Las varianzas residuales centradas por trayectoria son (0,02268; 0,12183; 0,03961); la mayor correlación cruzada centrada es ≈0,014. Los promedios por trayectoria revelan sesgos persistentes, en particular pared (entre −0,287 y +0,119 °C), y la referencia de baños es compartida. Cinco trayectorias no permiten estimar bien la covarianza de esos efectos comunes, que no son ruido blanco por muestra.
* En desarrollo, KF predice Ppp medio ≈0,0190 °C². El error cuadrático medio respecto a Tp es 0,0235 °C² nominal y 0,1782 °C² con puerta oculta; incluye sesgo, no es una varianza centrada. NIS medio: 2,65 nominal y 3,90 puerta oculta para tres mediciones; autocorrelación lag 1 de innovación RTD: 0,071 y 0,525. La comparación indica discrepancia de modelo, especialmente ante puerta oculta.

## Decisión y límites

Se conservan los filtros y matrices originales. La subrepresentación posterior PF se reproduce aun en un modelo perfectamente especificado; el gemelo añade sesgos, parámetros persistentes y puerta oculta. No se ha probado que el remuestreo sea la única causa ni se ha obtenido una corrección justificada que cumpla ambas condiciones. Las coberturas de cinco trayectorias son muy variables; no se garantiza la meta nominal del 95 %. No se ejecutaron nuevos ensayos independientes ni se ajustaron matrices para mejorar retrospectivamente la cobertura.

Comandos reproducibles desde la raíz: `python examen_3/verificar_auditoria_matematica.py`, `python examen_3/auditoria_matematica.py`, `python examen_3/sensibilidad_pf_auditoria.py` y las verificaciones `examen_3/verificar*.py`. Los experimentos escriben únicamente resultados de auditoría; no modifican el simulador ni los estimadores.
