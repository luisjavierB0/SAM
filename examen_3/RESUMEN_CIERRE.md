# Cierre de incertidumbre y validación independiente E3

**Conclusión: ejecución y comprobaciones completadas; la cobertura nominal del 95 % no queda validada.** El núcleo puede cerrarse como limitación documentada dentro del alcance, no como una demostración de que las incertidumbres cumplen la meta. No se cambió de simulador ni se añadieron estimadores distintos de Kalman lineal y PF bootstrap.

## Diagnóstico y corrección

Q es una covarianza discreta aplicada una vez cada 10 s, no una desviación ni una magnitud por segundo: diag(0,05²; 0,005²; 0,01²) °C²/paso. P0=diag(0,01; 0,01; 0,01) °C² es una incertidumbre supuesta de 0,1 °C sobre el estado inicial fijado por la separata. R=diag(0,153²; 0,353²; 0,266²) °C² aproxima las varianzas de las tres lecturas; no modela las correlaciones temporales ni los sesgos fijos. No se ajustaron P0, Q ni R para forzar cobertura en esta etapa.

En desarrollo 101–105, las varianzas globales observadas de errores de medición fueron aproximadamente 0,02307; 0,12307; 0,05763 °C², frente a las diagonales supuestas 0,02341; 0,12461; 0,07076. Los sesgos medios de pared por trayectoria oscilaron de -0,287 a +0,119 °C y la correlación temporal global de ese error fue 0,320. El residuo de transición de aire tuvo desviación 0,0645 °C/10 s con puerta conocida y 0,0913 con puerta oculta frente a σQ=0,05; con puerta oculta la correlación de primer retardo fue 0,543. Son comprobaciones descriptivas de cinco trayectorias, no estimaciones generales ni una justificación para sustituir fenómenos correlacionados por ruido blanco arbitrariamente mayor. Datos completos en `diagnostico_desarrollo.json`.

En el caso lineal gaussiano independiente coherente con P0, Q y R, la cobertura fue KF 95,11 %, PF200 58,75 %, PF1000 73,14 % y PF5000 93,61 %; el ancho PF/KF fue 0,497; 0,766 y 0,933, respectivamente. Son seis trayectorias temporales correlacionadas. La convergencia al aumentar N y las coberturas bajas con N exigidos evidencian una limitación de aproximación/empobrecimiento en este caso, sin demostrar que sea la única causa en el gemelo. Los tamaños 200 y 1000 se mantuvieron en la evaluación final; 5000 solo se usa en esta prueba independiente.

Se corrigieron los percentiles del PF: ahora se aplica la inversa de la distribución empírica ponderada antes de remuestrear, sin interpolar masa entre partículas. La prueba de pesos [0,01, 0,98, 0,01] sobre valores [0,1,2] devuelve [1,1]. En desarrollo nominal agregado, la cobertura PF200 cambió 44,97 % → 44,65 % y PF1000 65,13 % → 64,92 %; el RMSE no cambió. La corrección es matemática y no resuelve la subcobertura. Comparación completa en `antes_despues_desarrollo.csv`. La configuración y semillas se congelaron en el commit `6bad13b` antes de generar 301–305.

## Evaluación final independiente: semillas 301–305

Cada entrada de la tabla siguiente es la media de las métricas por trayectoria; los rangos son mínimos y máximos entre cinco trayectorias, no intervalos de confianza. El RMSE se promedia por trayectoria. La tabla completa `tabla_cierre.csv` también incluye sesgo, ancho, cobertura, variación, costos y segmentos de puerta y de eventos.

| Escenario | Método | RMSE medio °C | Sesgo medio °C | Ancho medio °C | Cobertura media | Rango de cobertura por trayectoria |
|---|---|---:|---:|---:|---:|---:|
| Nominal | KF | 0,102 | 0,040 | 0,539 | 100,0 % | 100,0–100,0 % |
| Nominal | PF200 | 0,098 | -0,014 | 0,184 | 59,5 % | 23,1–78,9 % |
| Nominal | PF1000 | 0,079 | 0,013 | 0,295 | 89,8 % | 77,5–96,9 % |
| Puerta oculta | KF | 0,272 | 0,222 | 0,539 | 60,1 % | 29,7–100,0 % |
| Puerta oculta | PF200 | 0,108 | -0,064 | 0,173 | 51,2 % | 28,1–79,6 % |
| Puerta oculta | PF1000 | 0,089 | -0,022 | 0,266 | 78,3 % | 63,5–92,9 % |
| Pérdida | KF | 0,259 | 0,211 | 0,539 | 63,6 % | 29,7–100,0 % |
| Pérdida | PF200 | 0,130 | -0,076 | 0,175 | 46,9 % | 22,7–78,0 % |
| Pérdida | PF1000 | 0,112 | -0,034 | 0,274 | 69,0 % | 49,9–87,6 % |
| Falla | KF | 0,284 | 0,235 | 0,539 | 58,2 % | 35,0–100,0 % |
| Falla | PF200 | 0,134 | 0,018 | 0,171 | 37,2 % | 20,5–57,9 % |
| Falla | PF1000 | 0,098 | -0,024 | 0,270 | 73,8 % | 61,4–92,8 % |

Las coberturas de puerta estable (cerrada al menos 600 s), en orden nominal / oculta / pérdida / falla, son: KF 100,0 / 61,2 / 64,8 / 59,5 %; PF200 59,5 / 52,7 / 48,6 / 38,4 %; PF1000 89,9 / 82,6 / 72,6 / 77,4 %. En el complemento de estabilidad de puerta son KF 100,0 / 51,9 / 54,2 / 47,2 %; PF200 58,9 / 38,7 / 29,8 / 23,3 %; PF1000 88,8 / 35,9 / 31,7 / 37,0 %. La tabla adicional incluye la ventana de pérdida y la de falla, que pueden solaparse con puerta estable bajo la definición de la separata.

Todos los anchos estables observados son ≤2 °C; la subcobertura impide considerar cumplida la meta de un intervalo nominal del 95 %. No se recortaron intervalos. En nominal, Neff medio fue 125,0 de 200 y 623,1 de 1000, con 5823 y 5907 remuestreos respectivamente sobre 21605 muestras; Neff instantáneo no garantiza diversidad genealógica. Tiempos medios aproximados de núcleo: KF 95–97 µs/muestra; PF200 367–370; PF1000 520–533 en esta máquina, sin E/S ni toda la lógica compartida.

## Alarmas

En los escenarios oficiales anteriores 201–205 y los nuevos 301–305 no se observaron excursiones verdaderas. En 301–305 no hubo falsas alarmas confirmadas ni casos indeterminados. La tasa de omisión y la demora de detección no son estimables sin episodios verdaderos; la ausencia observada no prueba probabilidad nula.

La prueba independiente **no oficial** usa semilla 909 y anula refrigeración durante 0–12 h. Tp cruza -15 °C en t=30340 s y alcanza -10,905 °C. El conteo es por muestras de 10 s; una omisión significa clasificar dentro cuando Tp está fuera y un intervalo que cruza el límite se registra indeterminado. Un episodio verdadero, 1287 muestras fuera:

| Método | Falsas alarmas | Omisiones | Indeterminadas durante excursión | Demora hasta confirmación |
|---|---:|---:|---:|---:|
| KF | 0 | 26 | 181 | 2070 s |
| PF200 | 0 | 147 | 70 | 2160 s |
| PF1000 | 0 | 120 | 100 | 2200 s |

La prueba previa de falla 4–12 h no produjo excursión; se extendió explícitamente la falla para comprobar la lógica. Estos datos no se mezclan con resultados oficiales. La demora es respecto al primer instante muestreado fuera y no prueba desempeño general de alarma; la mala cobertura limita la interpretación.

## Verificación y límites

Pasaron las diez pruebas existentes y de estrés: modelo, sensores, calibración, campaña térmica, filtros, intervalos y alarmas. `verificacion_cierre.log` comprobó además 40 ejecuciones de desarrollo/final, modos, huecos, PSD, pesos y reproducibilidad; mínimo autovalor de P 0,0024177 y máximo error de suma de pesos 1,14×10⁻¹³. Sin fallas numéricas en las ejecuciones finales. La primera ejecución del estrés falló por dos módulos con el mismo nombre; el error se conservó y se corrigió con carga explícita del módulo.

El estado inicial se conoce por el caso académico; Q/R siguen siendo simplificaciones y la retención de puerta/potencia durante 10 s no representa todas las conmutaciones. La incertidumbre de parámetros fijos, sesgos y puerta oculta genera errores correlacionados. La baja cobertura y los tamaños PF exigidos deben declararse como limitación. No se recomienda añadir un modelo complejo solo para forzar una cifra; cualquier desarrollo posterior exige semillas de prueba nuevas, ya que 301–305 también se han examinado.

## Entregables académicos pendientes

1. Un informe PDF por examen, máximo 5 páginas cada uno, sin código y con metodología, experimentos, resultados y conclusiones; el límite incluye figuras, tablas y referencias.
2. Publicar, cuando exista autorización, el único repositorio del grupo con ramas `examen-2` y `examen-3`; en cada entrega incluir enlace a su rama y el identificador del commit, con contribuciones identificables.
3. Un video por grupo y examen, máximo 10 minutos, que muestre desarrollo, pruebas, errores y correcciones; todos los integrantes deben aparecer y hablar con su voz real. Subirlo desde una cuenta institucional de YouTube como no listado y comprobar acceso del docente.
4. Cada integrante entrega el mismo informe y los enlaces en Classroom, identifica compañeros e incluye el enlace del video tanto en informe como en Classroom. Declarar el uso de IA y poder explicar y verificar código y resultados.
5. Verificar la actividad de sesión 08 y las rúbricas mencionadas, que no aparecen en los materiales; no inventar sus criterios. El plazo indicado en los enunciados es 9 de diciembre de 2026 a las 8:00 a. m. de Colombia.
