# Evidencias de sustentación: secuencia demostrable

Los videos son pendientes y deben mostrar aportes reales de todos; no recrear grabaciones ni atribuciones no verificadas. Pueden mostrarse historial, código, gráficas y registros, explicando fecha/configuración de cada resultado. El enunciado exige máximo 10 minutos, todos en cámara y con voz real, YouTube no listado desde cuenta institucional.

## E2

1. Inicio y balances: `git show 6f72acf`, `modelo_termico/congelador.py`, `EVIDENCIA_DESARROLLO.md`. Mostrar estados, parámetros, 4321 muestras y prueba física `python modelo_termico/verificar.py`; el historial relata el problema de desfase de Euler y corrección con eventos, sin inventar capturas.
2. RTD/NTC y ADC: `rtd.py`, `ntc.py`; `verificar_rtd.py` y `verificar_ntc.py` muestran inversión, resolución y saturación. `instrumentacion.py` y `verificar_instrumentacion.py` distinguen errores constantes y ruido por muestra.
3. Calibración: `git show 3e0ff96`, `calibracion.py`, `presupuesto_incertidumbre.md`, `verificar_calibracion.py`. Mostrar baños separados, referencia común, Jacobiano y contraste de 100 realizaciones.
4. Campaña: `git show 43e916f`, `DISENO_CAMPANA.md`, `resultados/campana/convergencia.csv`, `comparacion_escenarios.png`, `metricas.json`; explicar pares, 0/800 excursiones y no recuperación, no confundir ausencia con garantía. `AUDITORIA_E2.md` registra revisión posterior; fue incorporada a E2 en `e2583f6`.
5. Las salidas y verificaciones finales constan en la rama E2 `c5dca05`, `CIERRE_EXAMEN_2.md` y `cierre_pruebas_e2.log`, incluida la corrección de codificación de consola.

## E3

1. Construcción: `git show a115176`, `examen_3/simulador.py`, `estimadores.py`, `verificar.py`; mostrar que las señales no contienen Tp verdadera, que KF usa Joseph y que PF usa log-pesos, cuantiles ponderados y Neff.
2. Campaña inicial: `git show 7304872` y `8b19484`, `RESUMEN_CAMPANA.md`, `resultados/campana/tabla_comparacion.csv` y `innovaciones.json`: confrontar posterior, lectura ingenua de Ta y subcobertura PF. No presentar datos 201–205 como los de 40 semillas robustas.
3. Corrección documentada: `git show 6bad13b`, pruebas `verificar_pf_integral.py`; leer documentación de subdispersión en `AUDITORIA_MATEMATICA.md`, sin afirmar defecto de programación no demostrado. Los diagnósticos de puerta y comparaciones con referencia son experimentos históricos, no configuración final.
4. Congelación y evaluación robustas: `git show 60233e5`, `git show 51574c3`, `PROTOCOLO_ROBUSTO.md`, `parametros_congelados.json`, `resultados/robusto/cobertura_ancho_robusto.png`; explicar ampliación predictiva externa y tabla por trayectoria. Mostrar PF-200 puerta oculta 93,90 % y KF nominal 100 %, sin prometer 95 %.
5. Alarmas: `python examen_3/verificar_campana.py`, `python verificar_cierre.py`, `resultados/robusto/alarmas_estres.json`; distinguir inexistencia de excursiones oficiales de estrés con excursiones y la demora inducida.
6. Reproducción: `python verificar_cierre.py`, `python verificar_reproduccion_muestra.py` y `REPRODUCIBILIDAD.md`; explicar diferencia entre SHA de bytes y normalización Git y los límites de la muestra regenerada.

## Condiciones de entrega

Todos los integrantes deben aparecer en cámara, hablar con su propia voz y explicar aportes identificables; se permiten IA y bibliotecas con declaración y verificación. No existen todavía nombres completos del grupo, URL del repositorio, ni videos. Los PDF finales y enlaces de YouTube/Classroom se crearán en una etapa posterior. El historial Git identifica un autor configurado, no confirma por sí mismo el trabajo de otros integrantes.
