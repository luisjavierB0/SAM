# Matriz de trazabilidad E2/E3

C = cumplido con evidencia simulada; P = parcial/limitado; Pend. = pendiente. Se indican páginas de los originales, no criterios inventados. La evidencia física no se exige en el caso académico, pero los resultados no la sustituyen.

| Examen y requisito | Implementación y evidencia | Prueba | Estado / observación |
|---|---|---|---|
| E2 p.2; separata p.3–4: tres estados, balances/unidades | `modelo_termico/congelador.py`, `campana.py`, `EVIDENCIA_DESARROLLO.md` | `verificar.py` | C; temperaturas concentradas |
| E2 p.2: equilibrio, calentamiento, enfriamiento y retraso | `congelador.py`, `resultados/registro_pruebas.txt` | `verificar.py` | C en modelo simulado |
| E2 p.2: paso 1 frente 0,5 s | `resultados/campana/pruebas_campana.log` | `verificar.py`, `verificar_campana.py` | C para escenarios y semillas ensayadas; no convergencia uniforme |
| E2 p.2: termostato, sello, puerta manual y aleatoria | `congelador.py`, `campana.py`, `resultados/eventos_aleatorios.csv` | `verificar.py`, `verificar_campana.py` | C; eventos y trayectorias emparejadas |
| E2 p.2; separata p.5: RTD/NTC, pared, divisor y ADC | `rtd.py`, `ntc.py`, `instrumentacion.py`, CSV en `modelo_termico/resultados` | `verificar_rtd.py`, `verificar_ntc.py`, `verificar_instrumentacion.py` | C; resolución y saturación comprobadas |
| E2 p.2: tolerancias, sesgos y ruido | `instrumentacion.py`, `campana.py`, `presupuesto_incertidumbre.md` | `verificar_instrumentacion.py`, `verificar_campana.py` | C; variaciones fijas y ruido por muestra distinguidos |
| E2 p.2: calibración y baños independientes | `calibracion.py`, `validar_banos_campana.py`, `resultados/campana/validacion_banos_800.csv` | `verificar_calibracion.py` | C; referencia común; no se ajusta con validación |
| E2 p.2: fuentes y Jacobiano/MC | `presupuesto_incertidumbre.md`, `resultados/resumen_calibracion_incertidumbre.json` | `verificar_calibracion.py` | C condicionado a aire de una trayectoria; MC inicial 100 no prueba convergencia |
| E2 p.2: 100/200/400/800, escenarios | `DISENO_CAMPANA.md`, `resultados/campana/convergencia.csv`, `metricas.json` | `verificar_campana.py` | C de ejecución; P de convergencia general/eventos raros |
| E2 p.2: métricas por canal, ancho y cobertura | `resultados/campana/metricas.json`; `RESULTADOS_DEFINITIVOS.md` | `verificar_campana.py` | C para mediciones; los promedios no son réplicas independientes |
| E2 p.2: excursión, recuperación y recomendación | `resultados/campana/convergencia.csv`, `trayectorias_resumen.csv`, `RESUMEN_CAMPANA.md` | `verificar_campana.py` | C para simulaciones; 0/800 no demuestra probabilidad nula; recuperación no observada |
| E2 separata p.6: clasificación de alarmas y demora | `modelo_termico/resultados/alarmas_aire_complementarias.json`: RTD/NTC en tres trayectorias anteriores | `modelo_termico/verificar_alarmas_e2.py`: bordes y seis canales | P: sin excursiones de aire; no hay campaña de alarmas E2 de 800 trayectorias ni alarma validada de Tp |
| E3 p.2: separación verdad/mediciones y espacio de estados | `examen_3/simulador.py`, `estimadores.py`, `campana.py` | `examen_3/verificar.py`, `verificar_reproduccion_muestra.py` | C en pruebas; Tp y puerta oculta fuera del filtro |
| E3 p.2: F, B, H, observabilidad y P0/Q/R | `estimadores.py`, `DISENO_CAMPANA.md`, `RESUMEN_CAMPANA.md` | `verificar.py` | C como hipótesis nominales; incertidumbres persistentes no totalmente representadas |
| E3 p.2: KF y Joseph; canales ausentes | `estimadores.py`, `resultados/campana/innovaciones.json` | `verificar.py` | C; innovaciones/covarianzas registradas |
| E3 p.3: PF, log-pesos, Neff, cuantiles antes del remuestreo | `estimadores.py`, `resultados/consistencia_gaussiana.json` | `verificar_pf_integral.py`, `verificar.py` | C de implementación; P posterior subdispersa con N=200/1000 |
| E3 p.3: escenarios, semillas y misma medición | `DISENO_CAMPANA.md`, `PROTOCOLO_ROBUSTO.md`, `robusto_lotes.py` | `verificar.py`, `verificar_cierre.py`, `verificar_reproduccion_muestra.py` | C; prueba robusta congelada antes de semillas 630001–630040 |
| E3 p.3: comparación ingenua de aire y Tp | `resultados/campana/tabla_comparacion.csv`, `RESUMEN_CAMPANA.md` | `verificar_campana.py` | C en campaña original 201–205; no se atribuye intervalo de Tp al aire |
| E3 p.3: errores, cobertura, anchos, costos, fallas | `resultados/robusto/metricas_por_trayectoria.csv`, `resumen_por_escenario.csv` | `verificar_cierre.py` | C como resultados simulados; P meta global: PF-200 puerta oculta 93,90 %, sobrecobertura y gran variabilidad |
| E3 p.3 y separata p.6: alarmas | `campana.py`, `resultados/robusto/alarmas_oficiales.json`, `alarmas_estres.json` | `verificar_campana.py`, `verificar_cierre.py` | C funcional; P desempeño: cero excursiones oficiales, estrés solo 3 trayectorias |
| E2 p.3/E3 p.4: informe, repositorio y video | `REPRODUCIBILIDAD.md`, `EVIDENCIAS_SUSTENTACION.md`, repositorio GitHub publicado | inspección de ramas | P: repositorio publicado; pendientes PDF, videos, enlaces y Classroom. El autor declara trabajo individual; confirmar con el docente la modalidad si el enunciado exige grupos |
| E2/E3: rúbrica adjunta y sesión 08 | originales remiten a material no encontrado | inventario documental | No verificable; solicitar o localizar sin inventar contenido |
