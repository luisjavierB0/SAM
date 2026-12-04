# Investigación adaptativa de intervalos E3

## Diseño y decisión

Se conserva el gemelo E2, los estimadores y matrices originales y los q95 fijos del trabajo anterior. Se diseñó con 550001–550020, se ajustó con 560001–560020 y seleccionó con 560021–560030; posteriormente se reajustaron los candidatos con las 30 semillas de calibración. El commit `bc140e4` congela código, fórmulas, valores y criterio antes de generar prueba 570001–570030. Las cuatro condiciones de una semilla están emparejadas. El indicador elegido es NIS normalizado suavizado causalmente (factor 1/60 por paso), con umbral 0,88208. La diferencia relativa de error absoluto entre riesgo alto y bajo fue 13,8 % en desarrollo (IC bootstrap por trayectoria 10,8–16,2 %). Esta asociación no garantiza calibración condicional.

Los candidatos son dos niveles de ampliación y un factor multiplicado por `0,5 + NIS/0,88208`. Sus valores están en `parametros_adaptativos.json`. La estabilidad basada en puerta verdadera se utiliza solo offline para ajustar y evaluar; en operación no llegan al indicador ni Tp, ni puerta oculta, ni etiqueta de escenario. Al no cumplirse los criterios definidos de antemano en selección, se escogió q fijo para los tres filtros. Ambos candidatos permanecen exploratorios. La solución normalizada presenta anchos estables de hasta 5,348 °C en prueba; no se recortan. No se modificó el centro estimado.

## Prueba independiente

Cobertura estable media en porcentaje (30 trayectorias; se informa entre paréntesis la desviación estándar entre trayectorias):

| Método | Nominal | Puerta oculta | Pérdida | Falla |
|---|---:|---:|---:|---:|
| KF fijo | 99,94 (0,34) | 95,63 (10,68) | 95,67 (10,83) | 95,23 (11,43) |
| PF-200 fijo | 96,81 (6,52) | 93,64 (10,59) | 95,21 (6,74) | 94,21 (8,37) |
| PF-1000 fijo | 94,39 (12,99) | 89,36 (15,83) | 91,18 (15,22) | 90,81 (12,06) |
| KF niveles | 99,70 | 96,17 | 96,33 | 95,55 |
| PF-200 niveles | 96,98 | 94,68 | 95,77 | 94,87 |
| PF-1000 niveles | 95,05 | 90,91 | 92,32 | 92,00 |

Las mejoras exploratorias en puerta oculta son +0,54, +1,04 y +1,55 puntos porcentuales, respectivamente; la selección previa no autoriza adoptar ese candidato a posteriori. El ancho fijo estable máximo fue 1,328 °C KF, 1,030 °C PF-200 y 1,159 °C PF-1000; el 100 % cumplió ≤2 °C. Sus anchos medios por escenario están en el CSV. Aunque la cobertura de PF-200 se aproxima a 95 %, PF-1000 sigue hasta 5,64 puntos por debajo; el KF nominal sobrecubre. Las desviaciones entre trayectorias y los intervalos bootstrap impiden interpretar pequeñas diferencias como demostración concluyente. El radio Hoeffding individual para 30 trayectorias es conservador; no es una garantía simultánea sobre todos los escenarios.

La tabla `frontera_cobertura_ancho.csv` es retrospectiva: calcula **ampliación adicional no negativa** sobre cada alternativa; cuando ya se supera la meta devuelve el ancho actual, no el ancho mínimo global. Por ejemplo, en puerta oculta PF-1000 fijo muestra ancho medio 0,562 °C y la interpolación empírica requiere 0,674 °C para 95 % de cobertura de esa muestra (máximo 1,272 °C). Esta cifra descriptiva usa prueba y no constituye configuración nueva ni garantía futura. La media se calcula ponderando cada trayectoria por igual. Las muestras temporales no se tratan como réplicas independientes. No se afirma garantía conformal bajo dependencia temporal ni validación física.

## Alarmas

En las 120 trayectorias-escenario oficiales no hubo excursiones verdaderas, falsas confirmaciones ni intervalos indeterminados; omisión y demora no son estimables. En estrés separado de falla de 12 h, semillas 580001–580003, sí aparecieron excursiones. Por ejemplo, en 580003 el PF-200 posterior tuvo 68 muestras omitidas, 69 indeterminadas con verdad fuera y demora 1370 s; con q fijo tuvo 16 omitidas, 177 indeterminadas y demora 1930 s. Reducir omisiones vino acompañado de mayor indeterminación y demora, no necesariamente mejor detección. En los otros dos casos hay falsas confirmaciones antes de la excursión. Los resultados no se mezclan con escenarios oficiales.

## Reproducción y comprobaciones

Desde la raíz del repositorio, con NumPy, SciPy y Matplotlib ya instalados, en PowerShell:

```powershell
$env:FASE_ADAPTATIVO='desarrollo'; python examen_3/generar_adaptativo.py
$env:FASE_ADAPTATIVO='calibracion'; python examen_3/generar_adaptativo.py
# Ejecutar filtrar_adaptativo.py para cada semilla de cada fase estableciendo
# FASE_ADAPTATIVO y SEMILLAS_ADAPTATIVO (lista separada por comas).
python examen_3/diagnosticar_adaptativo.py
python examen_3/ajustar_adaptativo.py
# Solo después de congelar la configuración: generar y filtrar prueba.
$env:FASE_ADAPTATIVO='prueba'; python examen_3/generar_adaptativo.py
$env:SEMILLAS_ADAPTATIVO=(570001..570030) -join ','; python examen_3/filtrar_adaptativo.py
python examen_3/evaluar_adaptativo.py
python examen_3/estres_adaptativo.py
python examen_3/graficar_adaptativo.py
python examen_3/verificar_adaptativo_final.py
```

Para filtrar desarrollo/calibración usar respectivamente `(550001..550020)` y `(560001..560030)` en la misma variable. La ejecución original se paralelizó por grupos; el costo por muestra es orientativo y depende de la carga de máquina. Los NPZ grandes quedan locales sin registrar; los CSV, configuración, protocolo, gráficas y evidencia de pruebas se registran. Hay seis comprobaciones originales y adaptativas aprobadas en `pruebas.log`; `prueba_final.log` verifica manifiesto, semillas, futuro adversario, valores fijos y los 320 pares trayectoria–escenario. Una ejecución prematura de este último comprobador falló al contar un lote todavía incompleto y se repitió correctamente al terminar. La primera gráfica intentó usar pandas no instalado; se corrigió usando `csv` estándar y se inspeccionó visualmente.

No se ejecutaron nuevas investigaciones de estimadores, ni se cambió P0/Q/R. Las principales limitaciones siguen siendo la diversidad finita de partículas, el desajuste entre hipótesis de filtro y gemelo, la persistencia de errores de instrumentación y las perturbaciones ocultas. Una mejora futura justificable requeriría nuevos datos independientes y un modelo físicamente sustentado de esos efectos, sin reajustar con este conjunto de prueba.
