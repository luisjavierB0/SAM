# Comparación controlada de fuentes E3

**Recomendación: mantener ambos con funciones diferenciadas:** gemelo propio como fuente de los escenarios e instrumentación calibrada del proyecto; referencia oficial como control externo. Cambiar de simulador no elimina la subcobertura ni mejora consistentemente todos los filtros.

Se utilizaron semillas nuevas 1701–1705, cuatro escenarios, 4321 muestras cada 10 s y estimadores originales (huella en `configuracion.json`). Cada cifra agregada es la media de cinco métricas por trayectoria; la desviación estándar entre trayectorias, máximos, mínimos, NIS, innovaciones, Neff y remuestreo están en `tabla_comparativa.csv`, y los datos individuales en `detalle.csv`. Las semillas se cotejaron contra archivos versionados, nombres históricos y referencias a semillas en el código.

Las fuentes físicas inician en x=[−25,−25,−20,45] °C y usan las mismas unidades, muestreo y entradas observables: q es extracción térmica en W, Te ambiente, RTD y NTC miden Ta, pared mide Tw. Los escenarios oficiales ocultan la puerta salvo en nominal. Se omitieron canales durante 10 min y se forzó q=0 durante la falla. La verdad se usa solo para generar simulaciones y evaluar; no llega a los filtros.

## Diseño y limitaciones

* A: simulador del profesor sin modificar, incluidas sus condiciones instrumentales originales y RK4.
* B: modelo físico del gemelo E2, parámetros térmicos fijos, puerta conocida y ruido gaussiano blanco de medición con covarianza R. La variante B_modo_oficial oculta la puerta cuando corresponde al escenario y permite contrastes justos con C y E. B mantiene el modelo físico y su termostato; no inyecta el Q blanco del filtro.
* C: B_modo_oficial con sesgos uniformes independientes ±0,3 °C y constantes por canal/trayectoria, añadidos al mismo ruido. Es una perturbación controlada sintética posterior a la medición, no una réplica de la calibración de E2; en particular se añade a un ruido de pared con varianza R, por lo que la varianza total de C puede superar la del canal real.
* E: control adicional como C, pero con parámetros térmicos sorteados ±10 %. Comparte puertas, ambiente, sesgos y ruido con C; el cambio de física puede modificar la respuesta del termostato. E−C aísla el efecto total de la variación térmica bajo estas condiciones, no todos los efectos de D.
* D: gemelo E2 completo con tolerancias, calibración real del proyecto, sesgos y ruido; conserva RK2 y eventos interpolados.
* G: ensayo suplementario lineal gaussiano exactamente compatible con F, P0, Q y R; la media inicial es la misma, pero el estado inicial se sortea según P0. Sus entradas predeterminadas son conocidas y no representan los cuatro escenarios físicos.

A y D comparten por semilla los sorteos térmicos y ambiente, pero no las aperturas ni las fuentes instrumentales; el profesor reconstruye sensores con parámetros nominales y el gemelo usa calibración. Sus conmutaciones e integradores también difieren. Por tanto, A−D no atribuye causalmente esas diferencias a una sola fuente. El ruido sintético de C y el cambio de escenario pueden también interactuar con el error Monte Carlo del PF.

## Comparación de simuladores completos

Cada celda es **A referencia / D gemelo**; cobertura global y RMSE medios por trayectoria. La tabla completa agrega sesgo, ancho y operación estable.

| Escenario | Método | RMSE °C | Cobertura 95 % |
|---|---|---:|---:|
| nominal | KF | 0.253 / 0.134 | 63.9 / 85.7 % |
| nominal | PF200 | 0.182 / 0.129 | 28.6 / 53.7 % |
| nominal | PF1000 | 0.142 / 0.113 | 64.8 / 77.0 % |
| puerta_oculta | KF | 0.405 / 0.256 | 60.7 / 63.8 % |
| puerta_oculta | PF200 | 0.113 / 0.172 | 48.3 / 36.2 % |
| puerta_oculta | PF1000 | 0.105 / 0.119 | 66.8 / 68.2 % |
| perdida | KF | 0.406 / 0.256 | 58.2 / 63.8 % |
| perdida | PF200 | 0.188 / 0.195 | 37.5 / 31.8 % |
| perdida | PF1000 | 0.133 / 0.138 | 65.2 / 62.5 % |
| falla | KF | 0.422 / 0.274 | 54.4 / 62.4 % |
| falla | PF200 | 0.135 / 0.119 | 41.1 / 53.1 % |
| falla | PF1000 | 0.163 / 0.104 | 64.1 / 72.8 % |

En las 12 comparaciones escenario/método, A presenta cobertura mayor que D en tres y menor en nueve; no es una prueba poblacional de superioridad de D, pues solo hay cinco trayectorias y difieren realizaciones instrumentales y eventos. Las desviaciones entre trayectorias son amplias. Las coberturas no justifican declarar cumplida la meta del 95 %.

## Causas aisladas

* En B nominal con puerta conocida, la cobertura fue 100,0 % para KF, 62,0 % para PF200 y 82,8 % para PF1000. El 100 % de KF no demuestra calibración: B es determinista en proceso, mientras el filtro incluye Q y supone P0 no nula.
* En G exactamente gaussiano, cobertura promedio KF/PF200/PF1000: 90,8/42,8/65,9 %. Sus varianzas posteriores medias de Tp fueron 0,0190/0,0040/0,0095 °C². El Neff medio fue 125/200 y 623/1000, con remuestreo en 26,7/27,0 % de pasos. Esto reproduce la subrepresentación PF sin necesitar un gemelo no ideal; cinco trayectorias correlacionadas en el tiempo no estiman con precisión la cobertura poblacional.
* En nominal, introducir los sesgos controlados C−B cambió la cobertura de KF en −19,5 puntos porcentuales, PF200 en −24,3 y PF1000 en −21,3. Las desviaciones entre trayectorias de esas diferencias fueron 32,0, 44,6 y 26,8 puntos. Con puerta oculta el efecto medio en KF fue +7,3 puntos: los sesgos pueden compensar o agravar otro error, no tienen una contribución universalmente aditiva.
* En nominal, añadir variación térmica E−C cambió la cobertura de KF en −7,3 puntos y PF1000 en −12,9; con puerta oculta PF1000 cayó 15,3 puntos. Son contrastes emparejados de cinco realizaciones, no una descomposición precisa de la diferencia A−D.
* En B, ocultar la puerta en el escenario respectivo cambió el RMSE de KF de 0,017 a 0,257 °C y su cobertura de 100,0 a 68,3 %. Para A/D con puerta oculta, el NIS medio fue 4,67/3,89 (tres canales) y la correlación de innovación RTD lag 1 fue 0,536/0,505, frente a NIS 3,25/2,65 en nominal. Estas señales evidencian desajuste temporal en ambos.

## Validación y trazabilidad

Se verificaron la identidad por semilla de los parámetros térmicos del gemelo, emparejamiento de ruido y sesgos, ausencia de verdad en observaciones, pérdida y falla, integridad de 720 filas y límites de pesos/Neff. El primer intento paralelo se interrumpió al detectar un índice de semilla incorrecto; se corrigió, se añadieron aserciones específicas y se reemplazaron todos sus resultados. El código de estimadores y sus matrices se comprobaron sin modificaciones. Las cuatro verificaciones ejecutadas constan en `pruebas.log`. No se integró el detector de puerta, no se ajustaron matrices y no se hizo commit.

La figura `cobertura_comparada.png` muestra nominal y puerta oculta; las barras de error son desviaciones estándar entre cinco trayectorias, no intervalos de confianza. Las cifras son simuladas, no validación física del congelador.
