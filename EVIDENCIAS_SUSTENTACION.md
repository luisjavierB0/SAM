# Evidencias de sustentación: secuencia demostrable

Repositorio público: https://github.com/luisjavierB0/SAM. Las ramas académicas para la entrega son `examen-2` y `examen-3`; incorporan la documentación auditada. Las ramas `maintenance/*` se conservan como referencias de trazabilidad.

Los videos siguen pendientes. El autor declara haber desarrollado el trabajo individualmente; debe aparecer en cámara y explicar con voz propia el código, las decisiones y los resultados. El enunciado menciona grupos de 2–3 integrantes, por lo que conviene confirmar con el profesor que admite la modalidad individual. No inventar participantes ni atribuciones. Pueden mostrarse historial, código, gráficas y registros, indicando la fecha y configuración de cada resultado. El enunciado exige máximo 10 minutos y YouTube no listado desde la cuenta institucional.

## E2

1. Inicio y balances: `git show 6f72acf`, `modelo_termico/congelador.py`, `EVIDENCIA_DESARROLLO.md`. Mostrar estados, parámetros, 4321 muestras y prueba `python modelo_termico/verificar.py`; explicar el desfase de Euler y la corrección con tratamiento de eventos.
2. RTD/NTC y ADC: `rtd.py`, `ntc.py`, `verificar_rtd.py` y `verificar_ntc.py`; mostrar inversión, resolución y saturación. `instrumentacion.py` y su verificador distinguen errores constantes y ruido por muestra.
3. Calibración: `git show 3e0ff96`, `calibracion.py`, `presupuesto_incertidumbre.md`, `verificar_calibracion.py`. Mostrar baños separados, referencia común, Jacobiano y contraste de 100 realizaciones.
4. Campaña: `git show 43e916f`, `DISENO_CAMPANA.md`, resultados de `modelo_termico/resultados/campana`; explicar pares, 0/800 excursiones y no recuperación, sin confundir ausencia con garantía.
5. Cierre y pruebas: rama E2 `c5dca05`, `CIERRE_EXAMEN_2.md` y `cierre_pruebas_e2.log`.

## E3

1. Construcción: `git show a115176`, `examen_3/simulador.py`, `estimadores.py`, `verificar.py); mostrar que las señales no contienen Tp verdadera, que KF usa Joseph y que PF usa log-pesos, cuantiles ponderados y Neff.
2. Campaña inicial: `git show 7304872` y `8b19484`, `RESUMEN_CAMPANA.md`, `resultados/campana/tabla_comparacion.csv` e innovaciones. Distinguir posterior, lectura ingenua de Ta y subcobertura PF.
3. Diagnóstico: `git show 6bad13b`, `verificar_pf_integral.py` y `AUDITORIA_MATEMATICA.md`; no afirmar defectos no demostrados.
4. Congelación y evaluación robustas: `git show 60233e5`, `git show 51574c3`, `PROTOCOLO_ROBUSTO.md`, `parametros_congelados.json` y `cobertura_ancho_robusto.png`. Explicar ampliación predictiva externa. Mostrar PF-200 puerta oculta 93,90 % y KF nominal 100 %, sin prometer 95 %.
5. Alarmas: `python examen_3/verificar_campana.py`, `python verificar_cierre.py` y `alarmas_estres.json`; distinguir ausencia de excursiones oficiales del estrés con excursiones.
6. Reproducción: `python verificar_cierre.py`, `python verificar_reproduccion_muestra.py` y `REPRODUCIBILIDAD.md`; explicar normalización LF/CRLF y límites de la muestra.

## Condiciones de entrega

Todos los integrantes deben aparecer en cámara, hablar con su propia voz y explicar aportes identificables. Los PDF finales, videos y enlaces de Classroom siguen pendientes. El historial Git identifica un autor configurado, pero no confirma por sí mismo el trabajo de otros integrantes. Registrar los nombres, contribuciones y enlaces reales cuando estén confirmados; no inventarlos. Declarar IA y bibliotecas utilizadas según las instrucciones del curso.
