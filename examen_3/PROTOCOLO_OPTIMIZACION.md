# Protocolo de optimización final E3

## Datos y aislamiento

Diagnóstico, estimación y selección: únicamente semillas 101–105. Las series 201–205 y 301–305 ya se conocen y no se usan para decidir esta configuración. Validación posterior: semillas 401–405, generadas únicamente después del commit de congelación. Mismo archivo observable para KF, PF200 y PF1000; verdad y eventos reales solo se usan después de las estimaciones para evaluación.

## Configuración original

x0=[-25,-25,-20,45] °C; P0=diag(0,01,0,01,0,01) °C². Por cada paso de 10 s, Q=diag(0,05²,0,005²,0,01²) °C² y R=diag(0,153²,0,353²,0,266²) °C². Se emplea puerta observada en nominal y modo cerrado cuando está oculta. La incertidumbre inicial de 0,1 °C por estado es un margen conservador supuesto sobre un estado inicial que el caso académico fija; no se estima con la temperatura verdadera en operación.

## Candidato de puerta oculta

Cuando la puerta no se informa, en lugar del modo cerrado se usa su ocupación media p=55/(7200+55)=0,0075809786, derivada de duración uniforme 20–90 s (media 55 s) y espera exponencial de media 7200 s después del cierre. Es un solo modelo lineal promedio; no estima ni consulta la puerta verdadera. La misma F y Bd se aplican a KF y PF bootstrap.

La varianza adicional del aire por paso, 0,0063613185 °C², se estimó con las cinco trayectorias de desarrollo: para cada instante se compara la predicción de puerta conocida y cerrada sobre el mismo estado simulado, se calcula la varianza dentro de cada trayectoria y se promedian las cinco. El candidato usa Qaa=0,05²+0,0063613185=0,0088613185 °C² por 10 s cuando la puerta está oculta; el resto de Q, P0 y R permanece igual. Para puerta conocida se conserva íntegramente el modelo original. El término añade una aproximación de la variabilidad marginal de la puerta, no convierte las incertidumbres paramétricas fijas en ruido blanco. Las aperturas duran varios pasos y su error es autocorrelacionado: el Q blanco es una aproximación limitada, no una representación exacta de esa persistencia.

Las correlaciones entre canales después de centrar por trayectoria son pequeñas en desarrollo (máximo absoluto 0,0138); las cinco realizaciones no respaldan cambiar a R no diagonal. Los sesgos fijos de calibración y pared permanecen correlacionados temporalmente y no se afirman corregidos por R.

## Selección previa a prueba

En desarrollo, se ensayaron por separado modo medio, Q de puerta y ambos, con KF; y con PF200/PF1000 en puerta oculta. Se selecciona el candidato combinado si la evaluación completa de desarrollo mantiene o mejora la cobertura estable media y no deteriora el RMSE medio de cada método en los tres escenarios con puerta oculta, conserva ancho ≤2 °C y pruebas numéricas. La contribución de cada cambio por separado se conserva en `diagnostico_kf_candidatos.csv` y `candidatos_pf_puerta_oculta.csv`.

Antes de observar 401–405, se fija el criterio de adopción: para cada método, cobertura estable media sobre los tres escenarios ocultos mayor que la original; ningún escenario de esos tres debe perder más de cinco puntos porcentuales de cobertura estable; RMSE medio sobre ellos no debe empeorar más de 10 %; todos los anchos estables ≤2 °C; y no debe haber fallas ni regresiones. Nominal debe conservar exactamente el mismo resultado. Esta regla no exige ni implica 95 % y no reemplaza reportar los cinco valores por trayectoria. Si falla, se conserva el original; si se adopta y la cobertura sigue baja, se declara incumplimiento.

El método de estimación no cambia: KF lineal y PF bootstrap con N=200 y N=1000, mismos observables y Q/R correspondientes. N=5000 se usa solo para diagnóstico gaussiano. No se altera la verdad ni se amplían intervalos a posteriori.

### Aclaración de selección registrada antes de 401–405

La selección completa de desarrollo mostró una excepción al objetivo inicial de no deteriorar RMSE en cada escenario: PF200 en pérdida pasó de 0,13484 a 0,15068 °C global (diferencia +0,01584 °C; desviación entre trayectorias 0,03237 y 0,07269 °C). Su cobertura estable aumentó y su RMSE medio disminuyó en el conjunto de los tres escenarios ocultos. La regla inicial por escenario no se cumple literalmente. Se mantiene el combinado como **candidato**, no como versión adoptada, por la justificación física y para comprobar si la mejora agregada generaliza; el deterioro individual se informa sin ocultarlo. El criterio de adopción independiente fijado arriba permanece sin cambio y no se permitirá ajuste después de observar 401–405.
