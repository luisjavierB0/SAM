# Reproducibilidad y publicación pendiente

## Entorno verificado

Windows, Python 3.13.9, NumPy 2.5.1, SciPy 1.18.1, Matplotlib 3.11.2. No se realizó una instalación desde cero de paquetes: se verificó un clon limpio usando estas dependencias ya instaladas. En PowerShell usar `$env:PYTHONIOENCODING='utf-8'` para evitar el fallo de impresión de ≥ en consolas cp1252. Las versiones concretas son el entorno observado, no una garantía de compatibilidad con todas las plataformas. Los tiempos dependen del hardware/carga y no son reproducibles byte a byte.

E2, rama `examen-2` (cierre `c5dca05`): desarrollo 610000–610099, prueba 710000–710799. E3, rama `examen-3`: desarrollo inicial 101–105 y prueba 201–205; calibración robusta 620001–620040, prueba 630001–630040; estrés separado 580001–580003. Otros experimentos y semillas en sus protocolos históricos. En E2 los subconjuntos 100/200/400/800 están anidados. No utilizar semillas de prueba para selección.

## Comprobación corta sin campañas

Desde la raíz de la rama E3:

```powershell
$env:PYTHONIOENCODING='utf-8'
python verificar_cierre.py
python examen_3/verificar.py
python examen_3/verificar_campana.py
python examen_3/verificar_pf_integral.py
python examen_3/verificar_indicadores_adaptativo.py
python verificar_reproduccion_muestra.py
```

`verificar_cierre.py` recalcula medias, SD, máximos y proporción de cobertura individual de los 108 resúmenes a partir de las 4320 filas registradas, compara el contenido de fuentes y parámetros con Git `60233e5` normalizando únicamente finales de línea, comprueba separación de semillas y bordes de alarmas. `verificar_reproduccion_muestra.py` simula la semilla 630001 y reproduce RMSE, sesgo, cobertura y anchos en los 4 escenarios × 3 métodos × 3 intervalos; es una muestra, no la campaña completa. En un clon limpio ambos pasaron con el entorno anterior. Es necesario tener los objetos Git, por lo que para esta auditoría no sirve una descarga ZIP sin historial.

En el clon limpio `examen_3/robusto_verificar.py` puede fallar en el SHA crudo: el manifiesto histórico congeló archivos con LF/CRLF mezclados y Git los normalizó. Es una limitación del verificador histórico, no evidencia de cambio en parámetros; no se reescribió el commit. Use `verificar_cierre.py`. La comparación Git normalizada es independiente del SHA de bytes original, que no puede recuperarse exactamente tras normalizar. La primera ejecución de `robusto_verificar.py` de la campaña se lanzó prematuramente y quedó registrada; luego pasó sobre el conjunto completo local.

E2, desde la raíz de su rama:

```powershell
$env:PYTHONIOENCODING='utf-8'
python modelo_termico/verificar.py
python modelo_termico/verificar_rtd.py
python modelo_termico/verificar_ntc.py
python modelo_termico/verificar_instrumentacion.py
python modelo_termico/verificar_calibracion.py
python modelo_termico/verificar_campana.py
python modelo_termico/verificar_alarmas_e2.py
```

La última prueba integra solo dos semillas con pasos 1/0,5 s. Registro versionado en `cierre_pruebas_e2.log`; el primer intento de calibración falló por codificación y la repetición UTF-8 aprobó.

## Reproducción completa opcional

E2: `python modelo_termico/campana.py`, seguido de `validar_banos_campana.py` y `graficar_campana.py` en `modelo_termico/`; la campaña es costosa y sobrescribe sus salidas generadas. Trabajar en una copia. E3: seguir los comandos de `examen_3/RESUMEN_ROBUSTO.md`: generar y filtrar calibración, ejecutar `robusto_ajustar.py` y congelar sus parámetros; solo después generar y filtrar prueba y ejecutar `robusto_evaluar.py`. La calibración ya congelada debe permanecer identificada. Los NPZ no están versionados y se regeneran; no ejecutar esas etapas en el árbol de trabajo si se desea conservar salidas locales. No regenerar/ajustar con la prueba para elegir q. La verificación representativa anterior no modifica datos.

## Historial y publicación

E2 `c5dca05`, E3: `git rev-parse examen-3`; para inspeccionar `git log --oneline --all --graph`. Se incorporaron scripts y resultados agregados históricos no seguidos; muchos NPZ, datos y borradores siguen sin seguimiento, conservados localmente y no incluidos en el commit. El repositorio actualmente no tiene remoto configurado. Cuando el grupo facilite la URL real y autorice publicar: `git remote add origin <URL_REAL>` si no existe, luego `git push -u origin examen-2` y `git push -u origin examen-3`; verificar previamente ambas ramas y el acceso del docente. No ejecutar todavía. Registrar URL, commits finales y enlaces de videos en los informes y Classroom. No inventar autores ni aportes.
