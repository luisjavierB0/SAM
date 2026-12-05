# Resumen técnico de campaña E2

## Diseño

El diseño y las semillas están en `DISENO_CAMPANA.md`. Se generaron 100 trayectorias de desarrollo (610000–610099) y 800 de prueba (710000–710799), con subconjuntos de prueba anidados de 100, 200, 400 y 800. En cada trayectoria se sortean por separado capacidades y conductancias ±10 %, ambiente 23–27 °C, parámetros y sesgos instrumentales, eventos de puerta y ruido. Para cada semilla se comparan nominal, sello doble y falla con los mismos valores y eventos; la mejora usa el mismo estado nominal. La falla anula qc de 4 a 6 h.

Cada trayectoria calibra RTD y NTC con sus propias tolerancias, cuatro baños, 20 muestras por baño y referencia compartida; `validacion_banos_800.csv` evalúa únicamente en baños distintos con semillas independientes. La mejora promedia cuatro conversiones NTC con ruido independiente por lectura (la primera es compartida con el escenario nominal); no promedia sesgos ni errores comunes. Requiere que esas cuatro lecturas sean efectivamente independientes y rápidas frente al periodo de muestreo.

Los percentiles de error 2,5 y 97,5 se calcularon con muestras de aire estables de desarrollo y se fijaron antes de prueba. Para una medición m se usa [m−p97,5, m−p2,5]. La cobertura es el porcentaje de muestras de prueba que contienen su propia Ta verdadera. Pared se evalúa respecto a Tw, por separado. Se cuentan muestras estables si la puerta lleva 600 s cerrada; las demás se denominan no estables por puerta, incluida la primera ventana. Una falla con puerta cerrada puede ser estable según esa definición, aunque esté térmicamente perturbada. Las muestras de una trayectoria comparten sesgos y calibración; no deben tratarse como observaciones estadísticamente independientes.

La campaña usa el mismo balance físico, con un integrador vectorizado RK2 de paso 1 s, fracción temporal de apertura e interpolación de cruces de histéresis. Ante dos aperturas que compartan un paso el código se detiene explícitamente; ninguna de las 900 semillas empleadas presenta ese caso. Para dos semillas se comparó con paso 0,5 s: diferencias máximas de máxima Tp de 0,0000149 °C nominal, 0,0000019 °C sello doble y 0,0000027 °C falla. En el nominal sin puerta ni tolerancias se comparó con el RK4 original y la diferencia de máxima Tp fue 0,00000082 °C. Estas pruebas no demuestran convergencia uniforme de todas las señales ni de todas las realizaciones.

## Resultados de prueba: 800 trayectorias

| Escenario | P95 de máxima Tp (°C) | Excursiones | Tiempo fuera medio | RTD: RMSE / ancho / cobertura estables | NTC: RMSE / ancho / cobertura estables |
|---|---:|---:|---:|---|---|
| Nominal | -24,8635 | 0/800 | 0 s | 0,1530 °C / 0,5999 °C / 95,00 % | 0,3535 °C / 1,3854 °C / 94,99 % |
| Sello ×2 | -24,8677 | 0/800 | 0 s | 0,1530 °C / 0,6002 °C / 95,01 % | 0,3535 °C / 1,3850 °C / 94,98 % |
| Falla 4–6 h | -22,6728 | 0/800 | 0 s | 0,1531 °C / 0,6008 °C / 95,01 % | 0,3536 °C / 1,3854 °C / 94,98 % |
| Mejora NTC | -24,8635 | 0/800 | 0 s | 0,1530 °C / 0,5999 °C / 95,00 % | 0,1814 °C / 0,7091 °C / 94,93 % |

Todos los intervalos de aire estables cumplen el ancho máximo de 2 °C según estos límites constantes de desarrollo; esto no significa que se haya establecido cobertura para cada trayectoria. Sesgos y resultados de ventanas no estables se encuentran en `resultados/campana/metricas.json`. Pared estable: sesgo -0,0050 °C, RMSE 0,2662 °C, ancho 1,0220 °C y cobertura 94,89 % respecto a Tw.

En todas las condiciones se observaron cero excursiones y tiempo fuera de cero; el límite superior binomial bilateral del 95 % para probabilidad de excursión es 0,460 % por escenario con 800 trayectorias, no cero. La mayor Tp observada en falla fue -22,1263 °C. En los pares, sello doble cambió la máxima Tp en promedio -0,0071 °C y la falla +1,8092 °C frente al nominal; la histéresis y sus cambios de fase afectan la diferencia de máximos. La mejora cambia la medición, no la trayectoria térmica.

Para falla se definió recuperación como primera vuelta tras la hora 6 al valor de Tp de la hora 4 ±0,5 °C, con permanencia de 10 min; ninguna de las 800 se observó antes de la hora 12. Es un criterio operativo declarado, no equivale a excursión ni salida del intervalo de almacenamiento.

La mejora NTC reduce el RMSE estable de 0,3535 a 0,1814 °C y el ancho de 1,3854 a 0,7091 °C, manteniendo cobertura observada cercana al 95 %; su aplicación real depende de la independencia y velocidad de las lecturas. Los parámetros no se ajustaron con semillas de prueba.

## Convergencia y limitaciones

Los percentiles 95 de máxima Tp nominal para N=100, 200, 400 y 800 son -24,8696; -24,8673; -24,8663; -24,8635 °C; para falla son -22,7086; -22,6746; -22,6746; -22,6728 °C. Los cambios finales son pequeños en esta muestra, pero no bastan para afirmar convergencia general o ausencia de eventos raros. Los intervalos binomiales de excursión y los intervalos por ordenamientos del percentil están en `convergencia.csv`. Las comparaciones usan simulaciones; el resultado no es una medición física.

No se observaron saturaciones en las conversiones procesadas; cualquier saturación produce error explícito. Se comprobó que ningún par de aperturas de las semillas elegidas comparte paso de integración. Los registros de pruebas nuevas y anteriores están en `resultados/campana/`. Las pruebas previas no reemplazan validación experimental ni una evaluación exhaustiva de la precisión temporal de todos los estados.

## Preparación de E3 y pendientes al cierre histórico de esta campaña

El gemelo propio es viable como base: la adquisición es cada 10 s y el modelo genera ambiente, refrigeración, puerta y mediciones. La implementación de campaña actual guarda agregados, no un registro completo de todos esos canales por realización; antes de E3 hay que exportar datos de entrada y verdad por separado, permitir puerta oculta y pérdidas de medición, y comprobar explícitamente el manejo de canales ausentes. En el momento de esta campaña aún no se habían implementado filtros; posteriormente se desarrollaron en la rama E3. Se recomienda reutilizarlo tras esa adaptación y contrastar su interfaz con el simulador oficial, que ya separa mediciones y verdad.

Al cierre de esta campaña estaban pendientes el informe académico, video, publicación, revisión de rúbricas y actividad de sesión 08. El repositorio se publicó después; informe y video siguen pendientes. Para el examen deben reportarse también métricas de clasificación/alarma e intervalos en las condiciones pertinentes: esta campaña no implementa esa evaluación de alarmas, ni constituye una demostración de convergencia de eventos raros.
