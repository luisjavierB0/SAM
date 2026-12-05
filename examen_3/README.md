# Examen 3 — estimación de temperatura del producto

## Objetivo
Estimar la temperatura del producto (Tp), que no se mide directamente, a partir del gemelo térmico desarrollado en E2 y de los canales observables de aire y pared. La simulación mantiene separadas las mediciones, la verdad del producto y las salidas de los estimadores.

## Implementación conservada
- Modelo térmico y escenarios: `modelo_termico/`.
- Simulador de mediciones y verdad: `simulador.py`.
- Estimadores: `estimadores.py`, con Kalman lineal y filtro de partículas bootstrap de 200 y 1000 partículas.
- Verificadores: `verificar.py`, `verificar_pf_integral.py` y verificadores específicos.
- Diseño, protocolos y resultados: documentos `DISENO_*.md`, `PROTOCOLO_*.md`, `RESUMEN_*.md` y `resultados/`.

Los estimadores originales se conservan. Las alternativas exploradas (remuestreos, puertas probabilísticas y otros ajustes) no sustituyen la configuración oficial cuando no superaron el criterio de adopción.

## Resultado definitivo de intervalos
La calibración predictiva robusta se ajustó con las semillas 620001–620040 y se congeló en el commit `60233e5` antes de evaluar las semillas independientes 630001–630040.

El intervalo robusto se obtiene mediante una ampliación externa simétrica `[L-q, U+q]` de los límites originales. No modifica el centro ni la posterior del estimador y no constituye conformal prediction ni garantía formal del 95 %.

| Método | Cobertura estable mínima observada |
|---|---:|
| KF robusto | 95,86 % |
| PF-200 robusto | 93,90 % |
| PF-1000 robusto | 96,58 % |

Los máximos de ancho estable observados fueron 1,606 °C (KF), 1,238 °C (PF-200) y 1,244 °C (PF-1000). PF-200 presenta un escenario por debajo del 95 %. Hay sobrecobertura y heterogeneidad entre escenarios. Estos valores describen las trayectorias simuladas; no garantizan cobertura por trayectoria ni validación física.

En los escenarios oficiales no se observaron excursiones; por tanto, las tasas de omisión y las demoras de alarma no son estimables. El estrés con excursiones se informa por separado y no se mezcla con la evaluación oficial.

## Reproducción y verificación
Desde la raíz del repositorio, con las dependencias de `requirements.txt`:

```powershell
$env:PYTHONIOENCODING='utf-8'
python examen_3/verificar.py
python examen_3/verificar_campana.py
python examen_3/verificar_pf_integral.py
python examen_3/verificar_indicadores_adaptativo.py
python verificar_cierre.py
python verificar_reproduccion_muestra.py
```

Tres verificadores históricos opcionales (`verificar_analisis_balance.py`, `verificar_adaptativo_final.py` y `robusto_verificar.py`) pueden fallar antes de sus comprobaciones específicas porque comparan SHA-256 de bytes de texto y Git puede normalizar LF/CRLF en un clon. Sus manifiestos se conservaron sin cambios. No forman parte de la secuencia corta de entrega; `verificar_cierre.py` valida los resultados definitivos y `verificar_reproduccion_muestra.py` reproduce una trayectoria representativa. La semilla 630001 no equivale a regenerar toda la campaña.

La regeneración completa de las campañas es costosa y puede sobrescribir resultados. Debe realizarse en un clon o copia de trabajo, conservando la separación entre semillas de calibración y prueba. Nunca seleccionar parámetros usando las semillas 630001–630040.

## Limitaciones
- Datos y resultados simulados; no hay validación en un congelador físico.
- La cobertura es empírica y depende de los escenarios y trayectorias evaluados.
- PF-200 no alcanza 95 % en todos los escenarios.
- La sobrecobertura aumenta el ancho de los intervalos.
- Cero excursiones oficiales no permite estimar tasas de omisión ni demoras.
- Los resultados de estrés no constituyen una campaña de seguridad.

Consultar `RESUMEN_ROBUSTO.md`, `RESULTADOS_DEFINITIVOS.md`, `CIERRE_TECNICO_E2_E3.md` y `REPRODUCIBILIDAD.md` para el detalle y la trazabilidad.
