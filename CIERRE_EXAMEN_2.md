# Cierre verificable del examen 2

Repositorio académico: https://github.com/luisjavierB0/SAM. La rama académica de entrega para E2 es `examen-2`. Incorpora el cierre técnico y la auditoría documental mediante avance rápido, conservando el historial original y sin modificar los resultados científicos.

La rama conserva el gemelo y la campaña de `43e916f`; la auditoría posterior `3f53755` se incorporó sin cambiar sus resultados mediante cherry-pick `e2583f6`. El documento del profesor está en `EXAMEN 2/Enunciado_Examen_2_SAM_2026_2.pdf` y la separata en esa misma carpeta.

Resultados simulados de 800 pruebas, `modelo_termico/resultados/campana/metricas.json`: en nominal estable RTD sesgo 0,00042 °C, RMSE 0,1530 °C, ancho 0,5999 °C y cobertura 94,995 %; NTC 0,00085 °C, 0,3535 °C, 1,3854 °C y 94,990 %. Pared respecto a Tw: −0,00504 °C, 0,2662 °C, 1,0220 °C y 94,893 %. Anchos no recortados; estas coberturas agrupan muestras correlacionadas y no garantizan cada trayectoria. La mejora de cuatro lecturas NTC reduce RMSE a 0,1814 °C y ancho a 0,7091 °C si los ruidos son independientes y la adquisición suficientemente rápida.

Las 800 trayectorias por escenario no mostraron excursiones ni recuperación con el criterio adoptado; no implica riesgo nulo. Los pasos 1 y 0,5 s se compararon para dos semillas, no es convergencia uniforme. El presupuesto local está condicionado al aire simulado y 100 realizaciones MC son una verificación inicial. Véanse `modelo_termico/RESUMEN_CAMPANA.md`, `modelo_termico/AUDITORIA_E2.md`, `modelo_termico/presupuesto_incertidumbre.md` y los verificadores.

## Verificación registrada

En Python 3.13.9, NumPy 2.5.1, SciPy 1.18.1 y Matplotlib 3.11.2 se ejecutaron `modelo_termico/verificar.py`, `verificar_rtd.py`, `verificar_ntc.py`, `verificar_instrumentacion.py`, `verificar_calibracion.py` y `verificar_campana.py`. Todos aprobaron; la primera ejecución de `verificar_calibracion.py` falló al imprimir ≥ en la consola cp1252, y se repitió correctamente con `$env:PYTHONIOENCODING='utf-8'`. El registro inicial está en `cierre_pruebas_e2.log`.

La verificación complementaria `python modelo_termico/verificar_alarmas_e2.py` comprueba casos sintéticos y examina seis señales de aire en tres trayectorias existentes. Sin excursiones, omisión y demora no son estimables. No es evaluación de Tp ni campaña de alarmas de 800 trayectorias.

## Pendientes académicos

Elaborar el informe PDF de máximo cinco páginas; grabar el video de máximo diez minutos; completar la identificación y la contribución real del autor; entregar en Classroom y verificar el acceso del docente. El autor declara que desarrolló el trabajo individualmente. Como el enunciado menciona grupos de 2–3 integrantes, debe confirmarse con el profesor que acepta la modalidad individual. No inventar autores ni aportes. No se localizaron la rúbrica adjunta ni la actividad de sesión 08. Fecha indicada: 9 de diciembre de 2026, 08:00 hora Colombia.
