# Registro de pruebas de cierre — 2026-12-04

- E2 en worktree limpio de `examen-2`: `verificar.py`, `verificar_rtd.py`, `verificar_ntc.py`, `verificar_instrumentacion.py`, `verificar_campana.py` aprobaron. `verificar_calibracion.py` pasó tras repetir con `PYTHONIOENCODING=utf-8`: primer intento falló al imprimir ≥ en consola cp1252. Registro en la rama E2 `cierre_pruebas_e2.log`, commits `e2583f6`, `8651863`, `0490612`.
- E3: `verificar.py`, `verificar_campana.py`, `verificar_pf_integral.py`, `verificar_indicadores_adaptativo.py`, `robusto_verificar.py` aprobaron en el árbol original; salida `cierre_pruebas_e3.log`.
- Clon limpio E3: verificador histórico `robusto_verificar.py` falló por SHA de bytes LF/CRLF; no modifica filtros ni resultados. `verificar_cierre.py` compara blobs congelados normalizados con commit `60233e5` y verifica 4320 métricas, 108 agregados, semillas y fronteras de alarma: aprobado en árbol original y clon.
- Clon limpio: `verificar_reproduccion_muestra.py` regeneró semilla 630001 y coincidió en cuatro escenarios × tres estimadores × tres tipos de intervalo para RMSE, sesgo, cobertura, ancho medio y máximo; tiempo excluido por su variabilidad.
- La prueba de bordes verifica un intervalo incluido en [−50,−15], cruce de límite (indeterminado) y confirmaciones por encima/debajo con demoras. No existieron excursiones oficiales; tasa de omisión y demora no estimables. Se preserva el estrés complementario.
- Los verificadores de campaña no equivalen a volver a ejecutar 800/40 trayectorias ni certifican un equipo físico. Las 800/40 salidas agregadas corresponden a ejecuciones previas versionadas, y los NPZ grandes son regenerables no incluidos.
- La rama E2 `c5dca05` y los commits E3 `60233e5` (congelación) y `51574c3` (evaluación) no se reescribieron. El nuevo commit E3 de cierre se consulta con `git rev-parse examen-3`.

- E2: `verificar_alarmas_e2.py` aprobó casos sintéticos y examinó seis señales de aire en tres trayectorias ya disponibles; sin excursiones, omisión y demora no estimables. No es evaluación de Tp.
