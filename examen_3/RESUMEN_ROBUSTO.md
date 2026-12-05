# Calibración robusta E3: resultado final

## Diseño

Se conservan intactos gemelo E2, estimadores, centros, P0/Q/R y PF bootstrap original. La ampliación simétrica constante por método se ajustó con las 40 semillas 620001–620040. En cada escenario se calcula el cuantil empírico 95 % del score fuera del intervalo, dando igual peso a cada trayectoria; el candidato es el mayor de esos cuatro cuantiles y el q anterior. Así se evita reducir cobertura respecto al fijo, pero se puede sobrecubrir. No usa etiqueta de escenario, verdad ni información futura en operación. Estabilidad por puerta real se usa exclusivamente offline.

Se congelaron método y q en `60233e5` antes de generar 630001–630040. Las 40 semillas de prueba se emparejan entre escenarios y métodos; el bootstrap remuestrea trayectorias completas, no instantes. El procedimiento estima cobertura media por escenario, no garantiza 95 % para cada trayectoria ni constituye conformal prediction. Los intervalos de confianza son empíricos; no se declara garantía poblacional ni validación física.

| Método | q anterior por extremo (°C) | q robusto (°C) | Escenario que fija q en calibración | IC95 bootstrap de q robusto (°C) |
|---|---:|---:|---|---:|
| KF | 0,381126 | 0,519858 | Pérdida | 0,445–0,582 |
| PF-200 | 0,193688 | 0,231274 | Falla | 0,209–0,279 |
| PF-1000 | 0,143663 | 0,175327 | Falla | 0,144–0,242 |

El IC de PF-1000 incluye el q anterior y evidencia incertidumbre apreciable en la calibración. No se añadió un margen discrecional. Los cuatro cuantiles y sus IC individuales están en `cuantiles_calibracion.csv`.

## Prueba independiente: cobertura estable

Cada celda es porcentaje de cobertura media (desviación estándar entre 40 trayectorias, en puntos porcentuales).

| Método y ampliación | Nominal | Puerta oculta | Pérdida | Falla |
|---|---:|---:|---:|---:|
| KF fijo | 100,00 (0,00) | 92,61 (15,06) | 92,18 (15,87) | 91,00 (18,54) |
| KF robusto | 100,00 (0,00) | 96,27 (9,57) | 95,99 (9,93) | 95,86 (10,41) |
| PF-200 fijo | 96,69 (8,61) | 91,14 (17,38) | 95,78 (11,89) | 94,28 (11,06) |
| PF-200 robusto | 98,18 (6,28) | 93,90 (14,05) | 97,25 (10,10) | 96,64 (8,52) |
| PF-1000 fijo | 97,10 (6,23) | 97,76 (5,01) | 97,87 (3,37) | 94,51 (8,71) |
| PF-1000 robusto | 98,28 (4,19) | 98,70 (3,67) | 98,91 (2,24) | 96,58 (6,55) |

El mínimo de PF-200 queda 1,10 puntos por debajo de 95 %; existe sobrecobertura, especialmente KF nominal. La proporción de trayectorias con cobertura estable ≥95 % en el peor escenario del baseline fue 85 % KF, 77,5 % PF-200 y 77,5 % PF-1000; el promedio no debe confundirse con garantía individual. En esos escenarios las diferencias robusto−fijo fueron +4,85 pp KF (IC bootstrap pareado 2,02–8,27), +2,76 pp PF-200 (1,62–4,13) y +2,08 pp PF-1000 (1,19–3,14). Estos IC no corrigen comparaciones múltiples ni garantizan generalización.

La cobertura PF-1000 con puerta oculta fue 89,36 % en las 30 semillas anteriores y 97,76 % para el fijo en las 40 nuevas. Son muestras independientes diferentes: la diferencia ilustra la variabilidad de campaña, no el efecto del cambio de q. Las comparaciones causales de calibración usan los mismos datos y están en `diferencias_pareadas.csv`.

El ancho medio aumentó exactamente 2Δq: 0,2775 °C KF, 0,0752 °C PF-200 y 0,0633 °C PF-1000. Los anchos máximos estables del robusto fueron 1,6056, 1,2380 y 1,2444 °C respectivamente; todos los intervalos estables de la prueba quedaron ≤2 °C. El RMSE y el sesgo son idénticos por trayectoria, porque el centro no se modifica. Los promedios por escenario, percentiles 95 del ancho, cobertura global/perturbada, IC y proporciones individuales figuran en los CSV. El límite de 2 °C se verificó en esta muestra, no para todas las trayectorias posibles.

## Alarmas y decisión

En las 160 trayectorias-escenario oficiales no se observaron excursiones verdaderas, falsas confirmaciones ni intervalos indeterminados; la demora no es estimable allí. El estrés separado 580001–580003 tuvo falla de refrigeración por 12 h y excursiones. En la semilla 580003: KF demoró 2110→2550 s; PF-200 1930→2050 s y omisiones 16→7 muestras, con indeterminadas fuera 177→198; PF-1000 1920→2050 s. Hubo menos falsas confirmaciones en varios casos. La mayor indeterminación y el retraso impiden llamar a la reducción de omisiones una mejora de detección. Los aumentos máximos de demora fueron 440, 140 y 130 s; están dentro del criterio provisional ≤600 s fijado antes de prueba, pero tres casos no establecen seguridad operacional.

Conforme al protocolo previo, los tres candidatos mejoran el peor escenario del baseline con IC pareado inferior positivo, cumplen el ancho observado y el criterio de estrés. Se recomiendan **como calibraciones predictivas para simulación**, conservando accesible el baseline y declarando los límites. KF nominal sobrecubre y PF-200 puerta oculta no llega al 95 %; los filtros y sus posteriores siguen teniendo desajuste y no deben presentarse como incertidumbre física validada. Es razonable cerrar este ciclo técnico y pasar a la entrega académica con esas limitaciones; no hay evidencia aquí de un defecto de código que requiera seguir ajustando. El límite provisional de demora necesita evaluación física y requisitos reales antes de uso operativo.

## Pruebas y reproducción

Las pruebas originales y de causalidad están en `pruebas.log`; `verificacion.log` aprueba manifiesto, separación de semillas, q, 4320 métricas, centros idénticos y monotonicidad. La ejecución prematura de esa verificación se lanzó simultáneamente con el cálculo de métricas y falló porque aún no existía el CSV; se conserva en `verificacion_prematura.log`, y pasó al terminar la evaluación. La primera generación de calibración falló por colisión entre dos módulos `campana`; se corrigió la carga explícita del gemelo antes de generar datos. No hubo fallas numéricas en las ejecuciones filtradas. Los NPZ grandes permanecen locales y no se incluyen en Git.

En PowerShell desde la raíz (calibración debe congelarse antes de generar prueba):

```powershell
$env:FASE_ROBUSTO='calibracion'; python examen_3/robusto_lotes.py generar
$env:SEMILLAS_ROBUSTO=(620001..620040) -join ','; python examen_3/robusto_lotes.py filtrar
python examen_3/robusto_ajustar.py
# Congelar y registrar configuración antes de ejecutar las líneas siguientes.
$env:FASE_ROBUSTO='prueba'; python examen_3/robusto_lotes.py generar
$env:SEMILLAS_ROBUSTO=(630001..630040) -join ','; python examen_3/robusto_lotes.py filtrar
python examen_3/robusto_evaluar.py
python examen_3/robusto_estres.py
python examen_3/robusto_decidir.py
python examen_3/robusto_grafica.py
python examen_3/robusto_verificar.py
```

La ejecución utilizada se paralelizó por diez grupos; cada trayectoria conserva su propia semilla. `manifiesto.json` identifica los archivos exactos congelados. En esa etapa no se modificaron los modelos ni se había publicado en GitHub; la publicación se realizó posteriormente.
