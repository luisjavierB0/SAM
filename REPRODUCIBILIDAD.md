# Reproducibilidad — examen 2

El repositorio público es [SAM](https://github.com/luisjavierB0/SAM). La rama académica de entrega es `examen-2`; contiene el código, los resultados y la documentación auditada. Los resultados son simulados; no constituyen validación física.

Entorno observado: Python 3.13.9, NumPy 2.5.1, SciPy 1.18.1 y Matplotlib 3.11.2. Las tres dependencias externas están fijadas en `requirements.txt`; el 5 de diciembre de 2026 `pip install --dry-run --ignore-installed --no-cache-dir -r requirements.txt` resolvió las versiones para Python 3.13 de Windows. Esto no sustituye una instalación limpia ni garantiza otras plataformas.

Desde la raíz, en PowerShell:

```powershell
python -m pip install -r requirements.txt
$env:PYTHONIOENCODING='utf-8'
python modelo_termico/verificar.py
python modelo_termico/verificar_rtd.py
python modelo_termico/verificar_ntc.py
python modelo_termico/verificar_instrumentacion.py
python modelo_termico/verificar_calibracion.py
python modelo_termico/verificar_campana.py
python modelo_termico/verificar_alarmas_e2.py
```

Las siete pruebas pasaron en el árbol de mantenimiento; la sexta integra dos semillas con pasos 1 y 0,5 s. La última evalúa alarmas de aire en seis señales, no valida alarmas del producto. El registro está en `auditoria_final/pruebas_e2.log`.

La campaña completa usa semillas 610000–610099 para desarrollo y 710000–710799 para prueba; consultar `modelo_termico/DISENO_CAMPANA.md`, `RESUMEN_CAMPANA.md` y `resultados/campana/`. Una campaña completa puede sobrescribir salidas: ejecutarla en una copia, conservando resultados y configuración existentes. Cero excursiones observadas no implica probabilidad nula; la cobertura agregada no equivale a garantía por trayectoria.

El primer intento histórico de una prueba de calibración falló al imprimir un carácter en consola cp1252; repetir con `PYTHONIOENCODING=utf-8` pasó. No se reconstruyeron los filtros E3 en esta rama.
