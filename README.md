# SAM 2026-2: índice de cierre E2/E3

Los documentos de cierre son [CIERRE_TECNICO_E2_E3.md](CIERRE_TECNICO_E2_E3.md), [MATRIZ_CUMPLIMIENTO_E2_E3.md](MATRIZ_CUMPLIMIENTO_E2_E3.md), [RESULTADOS_DEFINITIVOS.md](RESULTADOS_DEFINITIVOS.md) y [REPRODUCIBILIDAD.md](REPRODUCIBILIDAD.md). Las síntesis para informes y evidencia de sustentación están en `PREPARACION_INFORME_E2.md`, `PREPARACION_INFORME_E3.md` y `EVIDENCIAS_SUSTENTACION.md`.

Rama `examen-2`: gemelo y campaña instrumentada; rama `examen-3`: estimadores y evaluación. Resultados simulados, sin validación física. El predictivo robusto E3 es una ampliación externa de la posterior, no una posterior distinta; PF-200 mantiene subcobertura y hay variabilidad. La auditoría de límites de archivo del manifiesto histórico y verificación en clon están en el índice de reproducibilidad. Las secciones siguientes son la bitácora histórica: sus menciones a funcionalidades «pendientes» reflejan el momento en que se escribieron, no el cierre actual.

---

# Primer desarrollo: congelador nominal

Los originales de `EXAMEN 2` y `EXAMEN 3` son copias de los documentos suministrados. Resultados simulados, no mediciones experimentales.

Requisitos: Python 3, NumPy y Matplotlib. Desde esta carpeta:

```powershell
python modelo_termico/verificar.py
python modelo_termico/congelador.py
```

El modelo implementa los tres balances de la separata, en °C, segundos y vatios térmicos. El termostato ideal comienza apagado, enciende a -24 °C y apaga a -26 °C; conserva su estado entre umbrales. Los eventos de puerta se expresan como intervalos [inicio, fin); la espera exponencial de media 2 h comienza después del cierre y la duración es uniforme de 20 a 90 s (semilla 101). Horizonte 12 h, estado inicial y parámetros nominales de la separata. Los CSV registran estados y operación cada 10 s; `eventos_aleatorios.csv` conserva los tiempos exactos.

Se usa RK4 de paso máximo 1 s y se divide el paso en eventos de puerta y umbrales localizados por bisección. Euler con decisiones por paso presentó un desfase de ciclos de hasta 2 °C frente a 0,5 s en 12 h; se cambió de método para resolverlo. La comparación RK4 con paso máximo 0,5 s se realiza sobre todos los puntos de 1 s y para los tres escenarios, con tolerancia de 0,1 °C. El resultado de la convergencia depende también del tratamiento de eventos; no demuestra exactitud física de los parámetros.

Los archivos en `modelo_termico/resultados` se regeneran al ejecutar el programa. La señal del producto es temperatura simulada real del modelo, no una medición. La gráfica incluye la diferencia entre apertura manual y puerta cerrada, y los estados muestreados de puerta y refrigeración. Para tiempos exactos de apertura véase el archivo de eventos.

Pendiente: cadena de sensores y ADC, calibración, incertidumbre y experimentos posteriores de E2; estimadores y escenarios de E3. No se encontraron las rúbricas adjuntas ni la actividad de sesión 08 entre los materiales disponibles. E2 y E3 vencen el 9 de diciembre de 2026 a las 8:00 a. m. de Colombia, según los enunciados. No se ha elegido el simulador de E3.

## RTD ideal (WP-02)

`python modelo_termico/rtd.py` lee los CSV térmicos ya generados (`cerrada`, `manual`, `aleatoria`) y escribe un CSV RTD por escenario con tiempo, aire verdadero y las seis variables de la cadena. Si faltan los CSV térmicos, generarlos primero con `python modelo_termico/congelador.py`. `python modelo_termico/verificar_rtd.py` ejecuta las comprobaciones. La gráfica `resultados/rtd_manual.png` compara aire verdadero y reconstrucción y muestra su diferencia.

La RTD ideal usa R0=100 ohm, alfa=0,00385 K^-1, divisor con Rlim=100 ohm, Vref=3,3 V y ADC de 16 bits. Se redondea al entero más cercano (empates al par de Python), y se limita el código a 0...65535. El paso de tensión es 3,3/65535 = 50,3548 µV; la resolución equivalente en temperatura depende del punto de operación. El error es de cuantización, no ruido ni incertidumbre total de medición.

El código 0 reconstruye 0 ohm y -1/alfa °C; el código 65535 reconstruye Vref, para el cual la inversión del divisor tiene denominador cero: se representa resistencia y temperatura como infinito, no como una medición finita. El modelo rechaza resistencia negativa y entradas no finitas. Fuera del intervalo didáctico la RTD lineal no debe interpretarse como un modelo validado de sensor real.

En una malla de 40.001 puntos de -50 a -10 °C, el máximo error absoluto de reconstrucción fue 0,007594 °C. La verificación también comprueba inversión analógica, monotonía, límites del ADC e integración de las 4.321 muestras por escenario. No se han añadido NTC, pared, ruido, tolerancias ni calibración.

## NTC ideal y canal de pared (WP-03)

Ejecutar `python modelo_termico/ntc.py` después de generar los CSV térmicos; crea `mediciones_ideales_cerrada.csv`, `mediciones_ideales_manual.csv` y `mediciones_ideales_aleatoria.csv` en `modelo_termico/resultados`. Cada fila conserva tiempo y las tres temperaturas verdaderas por separado de RTD, NTC y pared medida. La RTD se calcula con la función ya validada, y la pared ideal es exactamente Tw. `mediciones_ideales_manual.png` compara los canales con las temperaturas correspondientes; `python modelo_termico/verificar_ntc.py` verifica los resultados y su integración.

La NTC usa R25=10000 ohm, beta=3950 K, Rlim=100000 ohm y el mismo ADC ideal de 16 bits y Vref=3,3 V de la RTD. Los códigos 0 y 65535 no permiten una inversión válida de la NTC: la temperatura reconstruida se representa como NaN. Para resistencia negativa, nula o no finita en el modelo directo, temperatura no finita o igual/inferior al cero absoluto, o desbordamiento numérico, se rechaza la entrada. La temperatura ideal de pared no tiene ruido ni sesgo.

En una malla de 40.001 puntos desde -50 hasta -10 °C, el error máximo de reconstrucción NTC por cuantización es 0,001014073 °C. Es un resultado simulado con parámetros ideales, no la incertidumbre total de una medición real. No se han incorporado tolerancias, sesgos, ruido ni calibración.

## Instrumentación no ideal (WP-04)

Ejecutar `python modelo_termico/instrumentacion.py` con los CSV térmicos y los CSV ideales ya generados. Produce `mediciones_no_ideales_{cerrada,manual,aleatoria}.csv`, tres gráficas y `resumen_instrumentacion_no_ideal.json` en `modelo_termico/resultados`. Ejecutar `python modelo_termico/verificar_instrumentacion.py` para las comprobaciones. Los originales térmicos e ideales son únicamente entradas.

Según la separata (p. 5), se sortea una vez por trayectoria R0 y R25 uniformes ±0,1 %, alfa y beta uniformes ±0,5 % y sesgos uniformes ±0,3 °C independientes para RTD, NTC y pared. Para cada muestra se sortea ruido normal independiente con sigma de 0,15, 0,35 y 0,20 °C respectivamente. En RTD y NTC se suma sesgo y ruido a Ta antes de la conversión a resistencia y tensión; se usan parámetros reales perturbados en el sensor y nominales para la reconstrucción. La pared usa directamente zw=Tw+bw+vw; la separata no exige divisor ni ADC de pared. Los valores de Rlim y Vref son nominales: no se inventa una tolerancia para ellos, y no se duplica error de referencia común de divisor/ADC.

Semillas 42001 para parámetros y 42002 para ruido, con generadores locales separados del modelo térmico. Se reinicia la misma secuencia en cada escenario para una comparación emparejada: no son tres realizaciones instrumentales independientes. El resumen conserva parámetros reales simulados, semillas, sesgos, sigma, error medio, desviación y RMSE ideales y no ideales. No deben emplearse los parámetros reales simulados como información de calibración. Las muestras saturadas de RTD o NTC se marcan con temperatura NaN y se excluyen de las métricas no ideales, contando las inválidas; no hubo saturaciones en los escenarios generados.

Pendientes: variación de parámetros físicos de trayectorias, calibración y su referencia común por baño de sigma 0,05 °C, propagación de incertidumbre y campaña Monte Carlo. El error de referencia de calibración no se añade a las muestras de operación. La validación de distribuciones usa 5000 sorteos de parámetros de prueba, no una campaña de trayectorias ni resultados experimentales.

## Calibración e incertidumbre inicial

Ejecutar `python modelo_termico/calibracion.py` y `python modelo_termico/verificar_calibracion.py`. Se generan baños, resultados calibrados para los tres escenarios, 100 errores Monte Carlo, resumen JSON y gráfica en `modelo_termico/resultados`. El detalle de fuentes, correlaciones, hipótesis y limitaciones está en `modelo_termico/presupuesto_incertidumbre.md`.

Se ajustan dos rectas independientes con las medias de 20 lecturas por baño de calibración (-40, -30, -20, -10 °C) y una referencia ruidosa común por baño. Los baños -35, -25 y -15 °C se usan solamente para evaluar. La calibración no consulta los parámetros físicos verdaderos. La propagación local y las 100 realizaciones comparan errores calibrados de aire a la hora 1, con puerta cerrada, sobre una trayectoria térmica nominal fija: no es la campaña Monte Carlo térmica definitiva.

## Campaña experimental E2

`python modelo_termico/campana.py` ejecuta desarrollo y 800 trayectorias de prueba; luego `python modelo_termico/validar_banos_campana.py` evalúa los baños independientes y `python modelo_termico/graficar_campana.py` genera la comparación. `python modelo_termico/verificar_campana.py` comprueba emparejamiento y paso temporal. El diseño, supuestos y semillas están en `modelo_termico/DISENO_CAMPANA.md`; resultados y limitaciones en `modelo_termico/RESUMEN_CAMPANA.md` y `modelo_termico/resultados/campana`. Se requiere SciPy además de NumPy y Matplotlib.

## Examen 3: primera versión

La rama `examen-3` reutiliza el gemelo E2 y separa observaciones de verdad. Las instrucciones, supuestos y resultados preliminares, incluidas las coberturas deficientes del filtro de partículas, están en `examen_3/README.md`. El cierre técnico y pendientes de E2 están en `modelo_termico/AUDITORIA_E2.md`.

## Campaña E3

El diseño fijado antes de prueba, comandos y supuestos se encuentran en `examen_3/DISENO_CAMPANA.md`; la tabla única y el diagnóstico en `examen_3/RESUMEN_CAMPANA.md`. Se completaron cuatro escenarios con 101–105 y 201–205, pero la cobertura de intervalos sigue sin validarse. No ajustar con las semillas de prueba ya examinadas.

## Cierre técnico de incertidumbre E3

La configuración quedó congelada en `examen_3/DISENO_CIERRE.md` antes de las semillas independientes 301–305. El resumen, diferencias antes/después, prueba de estrés no oficial y limitaciones están en `examen_3/RESUMEN_CIERRE.md` y `examen_3/resultados/cierre`. La subcobertura persiste: no presentar los intervalos como validados.

## Optimización final E3

La evaluación independiente 401–405 no aprobó la adopción del candidato; se conserva la configuración original. Véanse `examen_3/PROTOCOLO_OPTIMIZACION.md`, `examen_3/RESUMEN_OPTIMIZACION.md` y la tabla de resultados en `examen_3/resultados/optimizacion`. Los intervalos siguen sin cobertura validada en todos los escenarios.
