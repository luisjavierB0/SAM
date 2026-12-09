# Examen 2 — modelo térmico, instrumentación e incertidumbre

Repositorio académico: https://github.com/luisjavierB0/SAM

La rama `examen-2` contiene el desarrollo del gemelo térmico de un congelador, la cadena simulada de medición RTD/NTC y pared, instrumentación no ideal, calibración, presupuesto de incertidumbre y campaña Monte Carlo.


## Informe final — Examen 2

- [Abrir informe final del Examen 2](EXAMEN%202/Informe_Examen_2_SAM.pdf)

## Video de sustentación — Examen 2

- [Ver video de sustentación del Examen 2 en YouTube](https://youtu.be/ypN8gXpuKfc)

## Estado

El cierre técnico y las limitaciones se documentan en [CIERRE_EXAMEN_2.md](CIERRE_EXAMEN_2.md), [modelo_termico/RESUMEN_CAMPANA.md](modelo_termico/RESUMEN_CAMPANA.md), [modelo_termico/AUDITORIA_E2.md](modelo_termico/AUDITORIA_E2.md) y [modelo_termico/presupuesto_incertidumbre.md](modelo_termico/presupuesto_incertidumbre.md).

Los resultados son simulados, no mediciones experimentales. Las coberturas reportadas agrupan muestras correlacionadas y no garantizan desempeño por trayectoria ni validación física. La ausencia de excursiones en 800 trayectorias no demuestra riesgo nulo.

## Reproducción

Desde la raíz del repositorio y con las dependencias instaladas:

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

Las campañas completas pueden sobrescribir resultados y requieren más tiempo; ejecutarlas en un clon o copia de trabajo. Las instrucciones y pruebas comunes están en [REPRODUCIBILIDAD.md](REPRODUCIBILIDAD.md).

Los originales del enunciado y la separata se conservan en `EXAMEN 2/`. La rama E3 reutiliza el modelo térmico para estimar Tp y se mantiene separada.

## Auditoría de mantenimiento

Consulte [INFORME_AUDITORIA_FINAL.md](INFORME_AUDITORIA_FINAL.md) y [MAPA_DEPENDENCIAS.json](MAPA_DEPENDENCIAS.json) para las pruebas, los resultados conservados y las limitaciones de verificadores históricos.
