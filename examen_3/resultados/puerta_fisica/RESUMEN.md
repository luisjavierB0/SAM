# Investigación focalizada: puerta oculta E3

**Decisión:** conservar el baseline de `02caa94`. El detector causal queda como experimento: la mejora de Kalman no se generaliza a las coberturas de ambos filtros de partículas. No se ajustó nada después de observar 601–605.

La comparación usa el gemelo E2, 501–505 para desarrollo y 601–605 para prueba, cuatro escenarios y 4321 muestras por trayectoria. La puerta del oráculo es la puerta muestreada cada 10 s: las aperturas físicas pueden empezar o terminar entre muestras. La verdad se usó solo para oráculo y evaluación. El manifiesto `congelacion_antes_601.json` registra fecha y huellas de la configuración antes de generar la prueba; todas las huellas coinciden después de la campaña.

En desarrollo, revelar la puerta redujo el RMSE de KF de 0,423 a 0,101 °C y elevó su cobertura de 59,9 a 97,6 %. El detector combina innovaciones RTD/NTC por precisión, usa el estado y covarianza del KF con pared, potencia y ambiente, y activa/desactiva el modo futuro mediante un umbral de 3 σ. La decisión de t afecta [t,t+10); no actualiza t con un modelo escogido con z(t). Durante ausencia de aire se fuerza el modo cerrado como aproximación explícita, no como verdad. La incertidumbre de selección de modo no se propaga; los intervalos son aproximados.

En prueba de puerta oculta hubo 32 aperturas, ninguna omitida, demora media 10,02 s (máxima 15,37 s), 123 verdaderos positivos y 78 falsos positivos por muestra: sensibilidad 87,2 % y precisión 61,2 %. Hubo 51 episodios positivos sin solapamiento con una apertura real. En desarrollo: 37 aperturas, ninguna omitida, precisión 73,3 %, sensibilidad 87,4 %, 45 episodios falsos, demora media 11,53 s. Un episodio se cuenta falso si ninguna de sus muestras coincide con puerta abierta. No hubo una apertura muestreada durante los 10 minutos sin sensores en 501–505 ni en 601–605: la incapacidad de detectar una apertura en ese intervalo no quedó evaluada con eventos reales.

## Prueba independiente: media de cinco trayectorias

Las celdas son baseline → detector. Cobertura global y estable en %, RMSE en °C. La desviación entre trayectorias, sesgo, anchos, varianza, Neff, ancestros, remuestreos y costo están en `resumen_independiente.csv`; los valores por trayectoria y segmento están en `detalle_independiente.csv`. Las innovaciones y NIS por trayectoria/segmento están en `innovaciones_independiente.csv`.

| Escenario | Método | RMSE global | Cobertura global | Cobertura estable |
|---|---|---:|---:|---:|
| nominal | KF | 0.179 → 0.179 | 82.1 → 82.1 | 81.2 → 81.2 |
| nominal | PF200 | 0.148 → 0.148 | 45.9 → 45.9 | 47.4 → 47.4 |
| nominal | PF1000 | 0.105 → 0.105 | 75.8 → 75.8 | 77.3 → 77.3 |
| puerta_oculta | KF | 0.281 → 0.198 | 66.8 → 73.9 | 67.5 → 73.2 |
| puerta_oculta | PF200 | 0.156 → 0.171 | 48.4 → 37.6 | 50.9 → 39.2 |
| puerta_oculta | PF1000 | 0.111 → 0.129 | 69.0 → 63.9 | 73.4 → 67.0 |
| perdida | KF | 0.282 → 0.198 | 66.7 → 73.4 | 67.5 → 72.8 |
| perdida | PF200 | 0.182 → 0.140 | 41.6 → 43.4 | 43.7 → 44.5 |
| perdida | PF1000 | 0.143 → 0.109 | 62.2 → 61.7 | 67.0 → 64.3 |
| falla | KF | 0.272 → 0.164 | 70.5 → 88.3 | 72.3 → 87.8 |
| falla | PF200 | 0.139 → 0.139 | 41.3 → 42.8 | 43.6 → 43.7 |
| falla | PF1000 | 0.145 → 0.147 | 63.6 → 55.8 | 68.1 → 57.5 |

En la prueba independiente, el mayor ancho estable observado del candidato fue 0,657 °C. Satisface el límite de ancho, pero no demuestra cobertura nominal del 95 %; las desviaciones entre cinco trayectorias son amplias. Por ejemplo, en puerta oculta KF tiene cobertura global 66,8 ± 24,4 % → 73,9 ± 28,6 % (desviación entre trayectorias). La lectura nominal no cambia al usar el detector porque la puerta ya se conoce.

Para puerta oculta independiente, NIS de KF pasa de 3,85 a 2,97 y la autocorrelación lag 1 de la innovación RTD de 0,49 a 0,16; son diagnósticos, no prueba de calibración. El costo medido de KF es aproximadamente 102 → 225 µs/muestra; incluye el detector para la variante. Los tiempos dependen de la carga y del entorno y no incluyen E/S.

## Incertidumbre persistente

En 501–505, las medias de error por trayectoria de RTD/NTC/pared y la covarianza centrada están en `instrumentacion_desarrollo.json`. Para pared, la varianza entre cinco medias fue 0,0307 °C² y la varianza centrada 0,0398 °C², coherentes descriptivamente con sesgo uniforme fijo ±0,3 °C (0,03 °C²) y ruido de σ=0,2 °C (0,04 °C²). En N observaciones, un sesgo común deja 0,03 + 0,04/N °C² de varianza del promedio, mientras tratar todo como ruido blanco daría ≈0,07/N. No se usó el sesgo verdadero para corregir filtros ni se añadieron estados: el enunciado especifica x=[Ta,Tp,Tw]. Las cinco realizaciones no permiten estimar de forma robusta toda la covarianza común de calibración.

El PF sigue subrepresentando la posterior aun con puerta conocida; la estimación dura del modo tampoco incorpora incertidumbre de clasificación. Ninguna de estas pruebas establece la meta conjunta de cobertura y ancho. Se recomienda conservar el experimento y continuar investigando estas limitaciones sin presentar el detector como solución definitiva.

Pruebas: diez verificaciones de E3 aprobadas, incluida causalidad por prefijos, aislamiento de verdad, ausencia de mediciones, puerta conocida y pruebas previas de filtros. Ver `../puerta_fisica_pruebas.log`. No se modificaron los estimadores ni el simulador; en esa etapa no se realizó publicación ni commit; la publicación y los commits de conservación se realizaron posteriormente.
