# Reproducibilidad y estado de publicación

Repositorio: https://github.com/luisjavierB0/SAM

## Entorno verificado

Entorno observado en las verificaciones registradas: Windows, Python 3.13.9, NumPy 2.5.1, SciPy 1.18.1 y Matplotlib 3.11.2. No se realizó una instalación desde cero de paquetes; se verificó un clon limpio usando estas dependencias ya instaladas. En PowerShell usar `$env:PYTHONIOENCODING='utf-8'` para evitar errores de impresión de caracteres no ASCII en consolas cp1252. Las versiones son el entorno observado, no una garantía de compatibilidad con todas las plataformas. Los tiempos dependen del hardware y la carga.

Instalación propuesta desde la raíz:

```powershell
python -m pip install -r requirements.txt
```

El 5 de diciembre se comprobó con `pip install --dry-run --ignore-installed --no-cache-dir -r requirements.txt` la resolución de versiones para Python 3.13 de Windows. No se instaló un entorno desde cero ni se certificaron otras plataformas.

E2, rama `examen-2` (cierre `c5dca05`): desarrollo 610000–610099, prueba 710000–710799. E3, rama `examen-3`: desarrollo inicial 101–105 y prueba 201–205; calibración robusta 620001–620040, prueba 630001–630040; estrés separado 580001–580003. No utilizar semillas de prueba para selección.

## Comprobación corta E3

Desde la raíz del repositorio:

```powershell
$env:PYTHONIOENCODING='utf-8'
python verificar_cierre.py
python examen_3/verificar.py
python examen_3/verificar_campana.py
python examen_3/verificar_pf_integral.py
python examen_3/verificar_indicadores_adaptativo.py
python verificar_reproduccion_muestra.py
```

`verificar_cierre.py` recalcula medias, desviaciones, máximos y cobertura de los 108 resúmenes a partir de 4320 filas registradas, compara fuentes y parámetros con Git `60233e5` normalizando finales de línea y comprueba separación de semillas y fronteras de alarma. `verificar_reproduccion_muestra.py` simula la semilla 630001 y reproduce RMSE, sesgo, cobertura y anchos en cuatro escenarios, tres métodos y tres intervalos; es una muestra, no la campaña completa.

Tres verificadores históricos opcionales (`examen_3/verificar_analisis_balance.py`, `examen_3/verificar_adaptativo_final.py` y `examen_3/robusto_verificar.py`) comparan SHA-256 de bytes de archivos de texto incluidos en manifiestos antiguos. En clones con normalización LF/CRLF pueden fallar en esa precondición, antes de ejecutar sus comprobaciones específicas. No se modificaron los manifiestos. No forman parte de la secuencia corta de validación de entrega; la integridad de los resultados definitivos se comprueba con `verificar_cierre.py` y la reproducción representativa con `verificar_reproduccion_muestra.py`, ambos aprobados. La limitación histórica queda registrada y no se presenta como una prueba aprobada.

## Comprobación corta E2

Desde la raíz de la rama E2:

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

La última prueba integra dos semillas con pasos 1/0,5 s. El registro versionado está en `cierre_pruebas_e2.log`; el primer intento de calibración falló por codificación y la repetición UTF-8 aprobó.

## Reproducción completa opcional

E2: `python modelo_termico/campana.py`, seguido de `validar_banos_campana.py` y `graficar_campana.py` en `modelo_termico/`. E3: seguir `examen_3/RESUMEN_ROBUSTO.md`: generar y filtrar calibración, ejecutar `robusto_ajustar.py` y congelar sus parámetros; solo después generar y filtrar prueba y ejecutar `robusto_evaluar.py`. Los NPZ grandes son regenerables y no todos están versionados. Ejecutar campañas en un clon o copia de trabajo porque pueden sobrescribir salidas. No ajustar con las semillas de prueba.

## Estado Git

Las ramas académicas `examen-2` y `examen-3` incorporan la documentación auditada mediante avance rápido. Las referencias `maintenance/e2-documentation-cleanup-20261205` y `maintenance/e3-documentation-cleanup-20261205` se conservan para trazabilidad y apuntan al mismo contenido auditado. No se reescribieron los commits originales ni los históricos de calibración y evaluación.
