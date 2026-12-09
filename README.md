# SAM 2026-2 — Exámenes 2 y 3

Repositorio académico: https://github.com/luisjavierB0/SAM


## Informe final — Examen 3

- [Abrir informe final del Examen 3](EXAMEN%203/Informe_Examen_3_SAM.pdf)

## Video de sustentación — Examen 3

- [Ver video de sustentación del Examen 3 en YouTube](https://youtu.be/WL-4L3r3XnM)

## Organización

- **Rama `examen-2`:** modelo térmico del congelador, instrumentación, calibración, incertidumbre y campaña simulada.
- **Rama `examen-3`:** estimación de la temperatura del producto mediante Kalman lineal y filtro de partículas bootstrap, con evaluación de intervalos predictivos.
- **Ramas de mantenimiento:** se conservan como referencias de auditoría. Sus cambios documentales se incorporan a las ramas académicas mediante avance rápido; para la entrega y revisión del curso se utilizan `examen-2` y `examen-3`.

## Estado técnico

Los resultados disponibles son simulaciones. No representan mediciones de un congelador físico ni validación experimental del equipo.

En E3 se conservan los estimadores originales. La calibración predictiva robusta es una ampliación externa de los intervalos, no una posterior nueva ni una garantía formal de cobertura. La evaluación independiente de 40 trayectorias mostró mínimos de cobertura estable de 95,86 % para KF, 93,90 % para PF-200 y 96,58 % para PF-1000. PF-200 no alcanza 95 % en todos los escenarios. Deben comunicarse también la sobrecobertura, la heterogeneidad y las limitaciones.

## Documentos de referencia

- [Cierre técnico E2/E3](CIERRE_TECNICO_E2_E3.md)
- [Matriz de cumplimiento](MATRIZ_CUMPLIMIENTO_E2_E3.md)
- [Resultados definitivos](RESULTADOS_DEFINITIVOS.md)
- [Reproducibilidad](REPRODUCIBILIDAD.md)
- [Preparación del informe E2](PREPARACION_INFORME_E2.md)
- [Preparación del informe E3](PREPARACION_INFORME_E3.md)
- [Evidencias para sustentación](EVIDENCIAS_SUSTENTACION.md)

## Entorno

Se documenta el entorno observado en [REPRODUCIBILIDAD.md](REPRODUCIBILIDAD.md). Instalar dependencias con:

```powershell
python -m pip install -r requirements.txt
```

Ejecutar los verificadores desde la raíz del repositorio y seguir las instrucciones específicas de cada rama. No ejecutar campañas completas sobre el árbol de trabajo que contiene resultados que se desean preservar.

## Alcance y limitaciones

La ausencia de excursiones en una campaña simulada no demuestra riesgo nulo. Los resultados de estrés se mantienen separados de los escenarios oficiales. Las métricas de cobertura son empíricas y no certifican desempeño físico ni garantía poblacional.

## Auditoría de mantenimiento

Consulte [INFORME_AUDITORIA_FINAL.md](INFORME_AUDITORIA_FINAL.md) y [MAPA_DEPENDENCIAS.json](MAPA_DEPENDENCIAS.json) para las pruebas, los resultados conservados y las limitaciones de verificadores históricos.
