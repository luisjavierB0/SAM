# Convergencia y validación de estimadores E3

**Decisión: conservar el baseline.** La variante experimental que ordena por Tp antes del remuestreo sistemático no cumple los criterios de desarrollo para PF-1000. No se alteraron estimadores ni matrices y no se activó el detector de puerta. El commit `a454640` congeló el baseline y el protocolo antes de generar las semillas independientes 2201–2205; `resultados/convergencia_pf/congelacion.json` contiene las huellas.

## Verificación matemática

El control gaussiano utiliza F y Bd exactas, x0 y P0, Q discreta por paso de 10 s, R y puerta conocidas. El KF proporciona la posterior gaussiana exacta de ese sistema. La prueba independiente de 100 pasos reconstruye inicialización, propagación, verosimilitud y log-pesos, momentos y covarianza ponderados, cuantiles antes del remuestreo, Neff y remuestreo sistemático, con mediciones completas, parciales y ausentes. También verifica la esperanza del número de descendientes; el ordenamiento aplica los mismos índices a todas las componentes. No se encontró un defecto demostrado en esas operaciones.

El estado Tp tiene observabilidad débil y movilidad de proceso pequeña. Los remuestreos sucesivos reducen la representación efectiva de su posterior: un ancestro inicial único no significa que los estados actuales sean idénticos, pues reciben ruido Q. Neff describe concentración de pesos en un instante y no mide por sí solo diversidad histórica o varianza de Tp.

## Convergencia gaussiana

Las celdas son media ± desviación estándar entre trayectorias. Se usan 20 trayectorias para 200/1000 y cinco de ellas para 5000/10000; los tamaños grandes son solo referencia diagnóstica. Cobertura y RMSE se calculan por trayectoria antes de resumir.

| Partículas | Trayectorias | Varianza PF / KF | Cobertura 95 % | Ancho °C | Diferencia RMS media PF−KF °C |
|---:|---:|---:|---:|---:|---:|
| 200 | 20 | 0.217 ± 0.052 | 45.5 ± 20.7 % | 0.211 | 0.126 |
| 1000 | 20 | 0.580 ± 0.142 | 74.6 ± 19.8 % | 0.370 | 0.081 |
| 5000 | 5 | 0.807 ± 0.104 | 89.9 ± 19.3 % | 0.467 | 0.039 |
| 10000 | 5 | 0.959 ± 0.145 | 91.1 ± 17.8 % | 0.514 | 0.039 |

KF en las 20 secuencias: cobertura media 94.9 % y RMSE 0.126 °C. La cercanía del 95 % en esta muestra no es una garantía poblacional. La varianza PF se aproxima a KF al crecer N; con cinco trayectorias para los tamaños grandes existe variabilidad y no se exige monotonía de cada métrica.
En una misma secuencia, cinco semillas de PF produjeron coberturas de 27,8–59,7 % con N=200 y 62,3–90,1 % con N=1000. Estas réplicas caracterizan variación algorítmica condicional; no se cuentan como nuevas trayectorias físicas.

## Variante de ordenamiento

Ordenar las partículas por Tp antes de la selección sistemática es una variante bootstrap válida que intenta reducir el error de remuestreo de esa marginal. No añade ruido ni modifica pesos anteriores al remuestreo. En las 20 secuencias gaussianas, la razón media de varianza cambió 0,217→0,244 para PF200 y 0,580→0,605 para PF1000; el error RMS PF−KF pasó 0,126→0,118 y 0,081→0,084 °C, respectivamente. La cobertura PF200 cambió 45,5→42,0 % y PF1000 74,6→75,4 %.

En desarrollo con el gemelo 501–505, el RMSE agregado PF200 cambió 0,161→0,123 °C y cobertura 42,1→48,0 %, pero PF1000 cambió 0,109→0,133 °C y 72,6→59,7 %. El candidato incumplió los dos criterios prefijados de PF1000; no se probó en semillas independientes ni se convirtió en configuración oficial.

## Gemelo propio: prueba independiente 2201–2205

Medias por trayectoria completa; cobertura estable calculada con puerta cerrada ≥600 s. El detalle y la dispersión de cada métrica están en los CSV.

| Escenario | Método | RMSE °C | Sesgo °C | Cobertura global | Cobertura estable | Ancho medio °C |
|---|---|---:|---:|---:|---:|---:|
| nominal | KF | 0.086 | 0.065 | 100.0 ± 0.0 % | 100.0 % | 0.539 |
| nominal | PF200 | 0.106 | 0.013 | 59.8 ± 8.0 % | 59.7 % | 0.194 |
| nominal | PF1000 | 0.082 | -0.003 | 87.6 ± 6.4 % | 89.9 % | 0.313 |
| puerta_oculta | KF | 0.484 | 0.392 | 47.0 ± 16.7 % | 49.3 % | 0.539 |
| puerta_oculta | PF200 | 0.137 | -0.048 | 44.6 ± 15.2 % | 47.6 % | 0.174 |
| puerta_oculta | PF1000 | 0.140 | -0.099 | 60.8 ± 21.4 % | 65.3 % | 0.264 |
| perdida | KF | 0.481 | 0.390 | 47.0 ± 16.8 % | 49.4 % | 0.539 |
| perdida | PF200 | 0.123 | -0.025 | 45.8 ± 21.5 % | 48.7 % | 0.176 |
| perdida | PF1000 | 0.142 | -0.057 | 66.1 ± 18.9 % | 70.0 % | 0.259 |
| falla | KF | 0.492 | 0.394 | 42.0 ± 5.6 % | 44.2 % | 0.539 |
| falla | PF200 | 0.128 | -0.052 | 40.7 ± 11.0 % | 43.0 % | 0.166 |
| falla | PF1000 | 0.118 | -0.013 | 70.4 ± 13.8 % | 76.2 % | 0.265 |

El ancho estable máximo observado fue 0,670 °C, menor a 2 °C; la cobertura de varios intervalos sigue claramente por debajo del 95 %. Cinco trayectorias no deben interpretarse como miles de réplicas independientes. KF nominal mostró 100 % en estas cinco y no por ello garantiza cobertura general.

En puerta oculta, KF tuvo NIS medio 4,73 para tres canales y autocorrelación lag 1 de innovación RTD 0,60; en nominal fueron 2,68 y 0,068. Neff medio en puerta oculta fue aproximadamente 119/200 y 595/1000, y las tasas de remuestreo 30,7 % y 30,5 %. El costo medido en esta máquina, con procesos concurrentes y sin E/S, fue aproximadamente 105 µs/muestra para KF, 423 para PF200 y 617 para PF1000; no es una medición de tiempo real garantizada.

## Modelo de incertidumbre y límites

* P0=diag(0,01;0,01;0,01) °C² es una dispersión inicial supuesta de 0,1 °C; el gemelo académico comienza en el estado nominal exacto.
* Q=diag(0,05²;0,005²;0,01²) °C² por 10 s es una aproximación de ruido blanco; no representa exactamente parámetros térmicos fijos por trayectoria, conmutaciones dentro de cada paso ni puerta oculta persistente.
* R=diag(0,153²;0,353²;0,266²) °C² aproxima errores instrumentales. No representa la correlación temporal de sesgos persistentes ni toda la referencia compartida de baños. El sesgo de pared uniforme ±0,3 °C tiene varianza 0,03 °C² y permanece durante la trayectoria; no equivale a sumarla como ruido blanco independiente en cada muestra.
* El gemelo E2 proporciona RTD y NTC calibradas; el simulador del profesor es una referencia externa con reconstrucciones nominales. La comparación previa `resultados/diagnostico_ab/RESUMEN.md` muestra diferencias de puertas e instrumentación. No se rediseñó el simulador ni se ajustó Q/R para forzar cobertura.

## Reproducción y entrega

Comandos desde la raíz del repositorio, en PowerShell:

```powershell
$env:SEMILLAS_PF = (2101..2120) -join ','
python examen_3/convergencia_pf.py
foreach ($seed in 501..505) { python examen_3/simulador.py --seed $seed }
$env:FASE_GEMELO = 'desarrollo'
$env:MODOS_PF = 'original,orden_tp'
foreach ($seed in 501..505) { $env:SEMILLA_GEMELO = "$seed"; python examen_3/evaluar_convergencia_gemelo.py }
foreach ($seed in 2201..2205) { python examen_3/simulador.py --seed $seed --out examen_3/resultados/convergencia_pf/datos_independientes }
$env:FASE_GEMELO = 'independiente'
$env:MODOS_PF = 'original'
$env:DATOS_GEMELO = 'examen_3/resultados/convergencia_pf/datos_independientes'
foreach ($seed in 2201..2205) { $env:SEMILLA_GEMELO = "$seed"; python examen_3/evaluar_convergencia_gemelo.py }
python examen_3/resumir_convergencia_pf.py
python examen_3/verificar_pf_integral.py
python examen_3/verificar_convergencia_pf.py
```

Los comandos reproducen resultados estadísticos con las mismas semillas; los tiempos varían. 2201–2205 ya han sido examinadas y no deben usarse como prueba ciega de cambios futuros. Diez verificaciones se registran en `resultados/convergencia_pf/pruebas.log`. Los resultados son simulados, sin validación física.

Para el cierre académico faltan los informes E2/E3 conforme a los enunciados, consignar explícitamente la subcobertura y límites, completar datos de autores y enlaces, revisar referencias y preparar las sustentaciones y videos. La publicación remota requiere autorización posterior. No se recomienda ampliar el algoritmo solo para forzar el 95 %.
