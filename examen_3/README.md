# E3: primera implementación funcional

**Balance de intervalos:** la calibración predictiva externa fijada en `f564773` mejoró la cobertura en 20 trayectorias nuevas sin superar 2 °C en los anchos estables observados. Es una capa empírica separada, no un posterior corregido ni garantía del 95 % por escenario. Ver `RESUMEN_BALANCE_INTERVALOS.md` y `PROTOCOLO_BALANCE_INTERVALOS.md`; el baseline permanece intacto.

**Investigación avanzada:** se compararon cuatro remuestreos y tres umbrales ESS, y se evaluó una puerta probabilística con semillas independientes. La configuración oficial sigue siendo la original; los candidatos quedan como experimentos por sus deterioros en PF1000 o el control gaussiano. Ver `RESUMEN_REMUESTREO_AVANZADO.md`, `PROTOCOLO_REMUESTREO_AVANZADO.md` y `resultados/remuestreo_avanzado/`. Las coberturas permanecen limitadas y 3201–3205 ya no son ciegas.

**Estado actualizado:** el PF bootstrap y el KF originales se conservan tras la auditoría de convergencia. El ordenamiento por Tp se investigó y no se adoptó; la selección se congeló en `a454640` antes de la prueba independiente 2201–2205. Los resultados, comandos, limitaciones y configuración están en `RESUMEN_CONVERGENCIA_PF.md` y `resultados/convergencia_pf/`. La meta de ancho estable se cumple en la campaña, pero los intervalos presentan subcobertura. Los apartados históricos que aparecen abajo conservan su contexto y no reemplazan este estado.

**Actualización de campaña:** la configuración actual y sus límites se documentan en `DISENO_CAMPANA.md` y el resumen final de la campaña. Los resultados de la tabla histórica al final de este archivo corresponden al P0 anterior, no a la configuración actual.

## Reproducción

Desde la raíz del repositorio, con Python, NumPy, SciPy y Matplotlib:

```powershell
python examen_3/simulador.py --seed 101
python examen_3/estimadores.py examen_3/datos/nominal_101_mediciones.csv --out examen_3/resultados/nominal_101_estimaciones.csv
python examen_3/estimadores.py examen_3/datos/perdida_101_mediciones.csv --out examen_3/resultados/perdida_101_estimaciones.csv
python examen_3/evaluar.py
python examen_3/verificar.py
```

El simulador utiliza el gemelo de E2 con parámetros térmicos e instrumentales sorteados por trayectoria y calibración por baños. Exporta nominal, puerta oculta, pérdida y falla. Cada archivo de mediciones contiene solo tiempo, extracción térmica aplicada, ambiente, RTD, NTC y pared; puerta solo en nominal. Verdad y parámetros reales van a archivos separados que `estimadores.py` nunca abre. La pérdida deja vacíos los tres canales desde la hora 6 por 10 minutos; la falla anula refrigeración entre 4 y 6 h. El simulador oficial usa los mismos tiempos y semántica principales, pero añade voltajes y usa reconstrucciones nominales; aquí se entregan temperaturas calibradas. Ambos mantienen verdad aparte. El generador del profesor se conserva intacto, pero no se ejecuta como segundo simulador en esta comparación.

Desarrollo previsto: semillas 101–105; prueba: 201–205. La evaluación inicial cubrió solo la 101 en nominal y pérdida; la campaña posterior cubre las cinco semillas por grupo. No se seleccionaron parámetros usando prueba. En el escenario pérdida, como en la referencia, la puerta se oculta también fuera del intervalo de datos ausentes; por eso no es un contraste aislado de pérdida contra el nominal con puerta conocida.

## Modelo y estimadores

La separata define x=[Ta,Tp,Tw], u=[qc,Te]. Para cada modo d, se forma la matriz aumentada [A B; 0 0] y se aplica su exponencial durante 10 s para obtener F y B discreta, sin invertir A. Se emplea modo de puerta conocido en nominal y cerrado nominal cuando la puerta está oculta. Potencia y puerta observadas se mantienen constantes entre muestras, aunque el simulador conmuta dentro de esos diez segundos; Q cubre parcialmente ese desajuste. La extracción es térmica, no potencia eléctrica.

Con puerta cerrada nominal, la matriz de observabilidad discreta de tres pasos tiene rango 3; sus valores singulares son aproximadamente [2,406; 1,727; 0,010]. El tercero pequeño indica sensibilidad limitada del producto y el rango por sí solo no garantiza precisión.

Ambos filtros usan la misma información inicial x0=[-25,-25,-20,45] °C y P0=diag(0,01,0,01,0,01) °C², basada en la condición académica inicial con dispersión inicial supuesta de 0,1 °C por estado (antes era diag(1,1,1) °C²). Cada paso de 10 s usa Q=diag(0,05²; 0,005²; 0,01²) °C², elección inicial heurística para errores de proceso, muestreo y modos; no se ajustó con las semillas de prueba. R=diag(0,153²; 0,353²; 0,266²) °C² aproxima los RMSE de RTD, NTC calibradas y pared de la campaña E2. R diagonal y Q constantes simplifican los sesgos persistentes, correlaciones de calibración y eventos de puerta; no se atribuye validez universal a sus intervalos.

Kalman resuelve sistemas lineales, usa forma de Joseph, conserva innovaciones y la covarianza completa. Partículas bootstrap inicia con la misma distribución, usa las mismas F, B, Q y R, calcula log-pesos con normalización estable, media y percentiles antes de remuestrear, y remuestreo sistemático si Neff<N/2. Si todas las verosimilitudes resultaran no finitas, detiene el cálculo con error explícito. Ambos eliminan los canales ausentes y, si faltan todos, únicamente predicen; las partículas conservan sus pesos. La salida registra suma de pesos, Neff y remuestreos.

## Resultados preliminares semilla 101

Los indicadores son de Tp frente a verdad exclusivamente en `evaluar.py`. El KF usa intervalo gaussiano media ±1,96√Ppp; partículas usa percentiles ponderados. Estos valores históricos son de desarrollo con P0 anterior, no resultados de la configuración actual:

| Escenario | Método | RMSE °C | Sesgo °C | Cobertura 95 % | Ancho medio °C |
|---|---|---:|---:|---:|---:|
| Nominal | KF | 0,1946 | 0,1783 | 100,0 % | 0,8860 |
| Nominal | PF 200 | 0,4685 | -0,3909 | 0,42 % | 0,2332 |
| Pérdida y puerta oculta | KF | 1,7002 | 1,4059 | 10,90 % | 0,8862 |
| Pérdida y puerta oculta | PF 200 | 0,5661 | -0,4601 | 22,75 % | 0,2639 |

Las coberturas bajas son un hallazgo: los intervalos no son confiables con esta configuración inicial. El comportamiento del PF puede estar relacionado con empobrecimiento de partículas y la observabilidad débil de Tp; debe investigarse, no atribuirse definitivamente a una causa ni ocultarse. Puerta oculta, Q/R simplificadas y entrada mantenida también limitan el modelo. Los valores de desarrollo requieren evaluación posterior y no justifican conclusiones generales ni garantizan calidad del estimador.

En la máquina de desarrollo, cada filtro conjunto con 200 partículas tardó aproximadamente 4 s para 4321 muestras. Las pruebas registradas verifican rango de observabilidad, PSD de covarianzas, pesos, remuestreo, ausencia parcial y total, predicción de Kalman durante el vacío, conservación de Neff y aislamiento de la verdad. `modelo_termico/verificar_campana.py` comprobó que la exportación adicional no cambió los resultados térmicos resumidos. El primer resultado no constituye una validación estadística definitiva.

Pendiente: depurar e investigar la baja cobertura, evaluación controlada con 200 y 1000 partículas, cinco semillas y cuatro escenarios, coste por muestra, línea base ingenua, métricas de alarma y cobertura, y mantener separación de desarrollo y prueba. No se han implementado EKF ni UKF ni informes definitivos.

## Campaña y diagnóstico posterior

`DISENO_CAMPANA.md` conserva la configuración fijada antes de prueba y `RESUMEN_CAMPANA.md` describe los resultados y límites. La tabla única es `resultados/campana/tabla_comparacion.csv`. Los resultados históricos de la tabla anterior usaron la configuración previa; `resultados/metricas_101.json` y las gráficas de semilla 101 fueron regenerados con la P0 actual.

Para regenerar: ejecutar `python examen_3/simulador.py --seed N` para N=101…105 y 201…205; después `python examen_3/consistencia.py`, `python examen_3/campana.py --grupo desarrollo`, `python examen_3/campana.py --grupo prueba`, `python examen_3/resumir_campana.py`, `python examen_3/diagnostico_innovaciones.py`, `python examen_3/graficar_campana.py`, `python examen_3/verificar_campana.py` y `python examen_3/verificar_resultados.py`. La medición de tiempo depende de la máquina y no será idéntica entre ejecuciones.

La comparación gaussiana converge de forma parcial al aumentar partículas, pero no valida los intervalos con 200 ni 1000; tampoco se alcanzó cobertura satisfactoria para el gemelo. Las 201–205 ya se han examinado: no deben reutilizarse como prueba independiente para elegir parámetros en una iteración futura.

## Validación independiente de cierre

`DISENO_CIERRE.md` congeló P0, Q, R, la corrección de cuantiles y las semillas antes de la evaluación 301–305. `RESUMEN_CIERRE.md` documenta la comparación por trayectoria, la subcobertura persistente, la prueba de estrés no oficial y los entregables pendientes. Los resultados están en `resultados/cierre`; los datos de estrés nunca se mezclan con los escenarios oficiales. Las semillas 301–305 ya se examinaron y no deben utilizarse como prueba independiente para futuros ajustes.

## Último ciclo de optimización

El candidato de puerta oculta fue congelado en `ef57aa6` y evaluado en 401–405. No superó la regla de adopción porque PF200 perdió cobertura y precisión durante la falla; la configuración original continúa como predeterminada. `PROTOCOLO_OPTIMIZACION.md` conserva el diseño previo a prueba y `RESUMEN_OPTIMIZACION.md` contiene diagnóstico, tablas y límites. El candidato se conserva solo para reproducir el análisis mediante `--modelo media_y_q`. Las semillas 401–405 ya fueron examinadas y no son un conjunto ciego para ajustes futuros.
