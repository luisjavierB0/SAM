# Informe de auditoría final SAM E2/E3

Fecha de comprobación: 5 de diciembre de 2026. Alcance: ramas de mantenimiento; los resultados son simulados, no validación física. El árbol original y sus 1.306 archivos sin seguimiento se inventariaron con tamaño y SHA-256 y se volvieron a cotejar: **0 cambios o pérdidas**. El inventario detallado permanece local fuera del repositorio por contener metadatos de archivos locales. No se usó `git clean`, `git reset`, `git stash`, merge ni fuerza.

## Referencias y ramas

- `examen-2` académico inicial: `c5dca05`; `examen-3`: `13b7800`.
- Mantenimiento E2: `b0aef9c` al inicio; mantenimiento E3: `7db3138` al inicio. Las referencias locales `refs/auditoria/maintenance-e2-inicial` y `refs/auditoria/maintenance-e3-inicial` preservan esas puntas.
- Commits de auditoría y registro: E2 `02599c4`, `3ef085d`; E3 `96148a6`, `9176ab1`; la punta final de cada rama se obtiene mediante `git rev-parse HEAD`. No se altera ni reescribe la historia. La publicación se verifica tras el commit en GitHub.
- [Rama mantenimiento E2](https://github.com/luisjavierB0/SAM/tree/maintenance/e2-documentation-cleanup-20261205) y [rama mantenimiento E3](https://github.com/luisjavierB0/SAM/tree/maintenance/e3-documentation-cleanup-20261205).

## Dependencias, estructura y conservación

`MAPA_DEPENDENCIAS.json` registra imports, literales de rutas y operaciones de lectura/escritura detectadas por AST en cada rama (16 scripts E2, 120 E3); es estático, no resuelve todas las rutas dinámicas. Dependencias externas detectadas: NumPy, SciPy y Matplotlib; coinciden con `requirements.txt` en ambas ramas. Python 3.13.9, NumPy 2.5.1, SciPy 1.18.1 y Matplotlib 3.11.2 se encontraron instalados. La resolución de ruedas para Windows/Python 3.13 fue verificada con `pip install --dry-run --ignore-installed --no-cache-dir`; no se probó instalación limpia ni otra plataforma. `.gitignore` ya cubre caché, entornos, temporales y patrones comunes de secretos; no ignora globalmente resultados.

El inventario de blobs duplicados se conserva en `auditoria_final/duplicados_versionados.json`: E2 1 grupo; E3 59 grupos, 185 entradas. Incluyen separatas, verdades por escenario, parámetros y registros. El contenido idéntico no demuestra intercambiabilidad de rutas o significado; los verificadores históricos las consumen por ruta. **Archivos científicos o históricos eliminados: ninguno.** Se conservaron todos los NPZ, CSV, JSON, PNG y LOG versionados, incluidas salidas agregadas, configuraciones, manifiestos y protocolos; no se trasladaron duplicados ni se reescribió su historia. Se privilegia trazabilidad sobre reducción de tamaño.

Antes/después se compararon por SHA-256 todos los CSV/JSON/NPZ/PNG/PDF versionados de resultados: **idénticos**. Cambió únicamente documentación histórica en `resultados/puerta_fisica/RESUMEN.md` para fechar afirmaciones. No se cambiaron semillas, estimadores, parámetros ni datos científicos. La dependencia de archivos sin seguimiento se comprobó antes de pruebas obligatorias: no se detectaron referencias literales y todas pasaron sin esos datos. Para dos verificadores históricos opcionales se copiaron, con SHA cotejado y sin sobrescribir, tres NPZ locales a un árbol aislado: `balance_intervalos/gemelo_calibracion.npz` y `comparacion_controlada/gemelo_fijo.npz`, `gemelo_variable.npz`; se excluyen de los commits. Sus originales siguen intactos.

## Pruebas e incidencias

E2: `verificar.py`, `verificar_rtd.py`, `verificar_ntc.py`, `verificar_instrumentacion.py`, `verificar_calibracion.py`, `verificar_campana.py`, `verificar_alarmas_e2.py`: **7/7 aprobadas**. E3: `examen_3/verificar.py`, `verificar_campana.py`, `verificar_pf_integral.py`, `verificar_indicadores_adaptativo.py`, `verificar_cierre.py`, `verificar_reproduccion_muestra.py`: **6/6 aprobadas**. La semilla 630001 reprodujo cuatro escenarios, tres filtros/variantes y tres tipos de intervalo. Registros en `auditoria_final/pruebas_e2.log` y `auditoria_final/pruebas_e3.log` en su respectiva rama.

Pruebas históricas complementarias: `verificar_balance_intervalos.py` y `verificar_comparacion_controlada.py` inicialmente fallaron por NPZ no versionados y **aprobaron tras copiar** los tres archivos anteriores; se preservan ambos registros de la incidencia. `verificar_analisis_balance.py`, `verificar_adaptativo_final.py` y `robusto_verificar.py` fallaron al comparar SHA-256 de bytes de archivos de texto con finales LF/CRLF distintos. En los tres casos el fallo ocurre en la precondición del manifiesto, antes de ejecutar las aserciones específicas del experimento. Los manifiestos históricos no se cambiaron. Son verificadores opcionales de experimentos exploratorios/históricos y no forman parte de la secuencia de aceptación del cierre; no se afirma que hayan aprobado. La integridad de los resultados definitivos se comprueba con `verificar_cierre.py`, y la reproducción representativa con `verificar_reproduccion_muestra.py`; ambas pasaron, junto con los seis verificadores E3 obligatorios. Por tanto, la auditoría del repositorio se considera **completa para la entrega académica del código**, con la limitación de portabilidad histórica expresamente documentada. Registros sanitizados en `auditoria_final/pruebas_historicas_opcionales.log` y `pruebas_historicas_con_copias.log` de E3.

La auditoría documental detectó en E2 un enlace roto a `REPRODUCIBILIDAD.md`; se creó el documento con los comandos apropiados. Se identificaron textos históricos sobre publicación y filtros ya disponibles y se contextualizaron por etapa. Se mantuvieron pendientes los informes y videos. La publicación no crea validación física.

Seguridad: revisión por patrones de 922 blobs del historial y 372 miembros comprimidos, sin coincidencias conocidas de claves. Una búsqueda por patrones no garantiza ausencia de todo secreto ni inspección semántica completa. No se reescribió historial.

## Resultados E3 definitivos antes/después

La comparación de hashes establece igualdad exacta de los CSV/JSON; la siguiente tabla se obtuvo de `examen_3/resultados/robusto/resumen_por_escenario.csv`. Se trata de 40 trayectorias independientes por escenario, operación estable, intervalo predictivo robusto. Cobertura es media, no garantía; los centros estimados se mantienen.

| Escenario | Método | RMSE °C | Sesgo °C | Ancho medio/máximo °C | Cobertura % | N |
|---|---|---:|---:|---:|---:|---:|
| nominal | KF | 0.1423 | -0.0135 | 1.5807/1.6056 | 100.00 | 40 |
| nominal | PF-200 | 0.1161 | 0.0141 | 0.6586/1.2380 | 98.18 | 40 |
| nominal | PF-1000 | 0.1170 | 0.0004 | 0.6677/1.2444 | 98.28 | 40 |
| puerta_oculta | KF | 0.3050 | 0.2319 | 1.5807/1.6055 | 96.27 | 40 |
| puerta_oculta | PF-200 | 0.1464 | -0.0484 | 0.6527/1.2380 | 93.90 | 40 |
| puerta_oculta | PF-1000 | 0.1120 | -0.0416 | 0.6356/1.1444 | 98.70 | 40 |
| perdida | KF | 0.3078 | 0.2343 | 1.5809/1.6056 | 95.99 | 40 |
| perdida | PF-200 | 0.1253 | -0.0441 | 0.6558/1.2380 | 97.25 | 40 |
| perdida | PF-1000 | 0.1105 | -0.0319 | 0.6336/1.0801 | 98.91 | 40 |
| falla | KF | 0.3208 | 0.2433 | 1.5807/1.6055 | 95.86 | 40 |
| falla | PF-200 | 0.1364 | -0.0195 | 0.6550/1.2380 | 96.64 | 40 |
| falla | PF-1000 | 0.1298 | -0.0153 | 0.6347/1.1034 | 96.58 | 40 |

El mínimo de PF-200 con puerta oculta es 93,90 %, con sobrecobertura en otras condiciones; no se afirma cobertura nominal garantizada. `parametros_congelados.json`: q por extremo KF 0,5198579329; PF-200 0,2312744991; PF-1000 0,1753270362 °C, sin cambios.

## Resultados E2 definitivos antes/después

`modelo_termico/resultados/campana/metricas.json` permanece idéntico. Nominal estable, 800 trayectorias: RTD sesgo 0,00042 °C, RMSE 0,15295 °C, ancho 0,59991 °C, cobertura 94,995 %; NTC sesgo 0,00085 °C, RMSE 0,35345 °C, ancho 1,38537 °C, cobertura 94,990 %. Pared se evalúa frente a Tw. Sello duplicado, falla y mejora figuran en el JSON y `RESULTADOS_DEFINITIVOS.md` de E3. Sin excursiones observadas no se infiere riesgo nulo.


| Escenario E2 | Canal | Sesgo °C | RMSE °C | Ancho medio=máximo °C | Cobertura % |
|---|---|---:|---:|---:|---:|
| nominal | RTD | 0.00042 | 0.15295 | 0.59991 | 94.995 |
| nominal | NTC | 0.00085 | 0.35345 | 1.38537 | 94.990 |
| nominal | pared | -0.00504 | 0.26623 | 1.02196 | 94.893 |
| sello_duplicado | RTD | 0.00042 | 0.15296 | 0.60020 | 95.007 |
| sello_duplicado | NTC | 0.00085 | 0.35345 | 1.38499 | 94.980 |
| sello_duplicado | pared | -0.00504 | 0.26623 | 1.02196 | 94.893 |
| falla | RTD | 0.00046 | 0.15310 | 0.60083 | 95.007 |
| falla | NTC | 0.00095 | 0.35361 | 1.38536 | 94.978 |
| falla | pared | -0.00504 | 0.26623 | 1.02196 | 94.893 |
| mejora_ntc | RTD | 0.00042 | 0.15295 | 0.59991 | 94.995 |
| mejora_ntc | NTC | 0.00082 | 0.18136 | 0.70905 | 94.931 |
| mejora_ntc | pared | -0.00504 | 0.26623 | 1.02196 | 94.893 |

Estos anchos de E2 son constantes por canal y escenario; el máximo coincide con el medio. La tabla E3 y sus archivos de datos están en la rama académica `examen-3`; el archivo de métricas E2 está disponible en ambas ramas académicas.

## Enlaces, tamaño y situación

La exploración de enlaces Markdown relativa al árbol encontró inicialmente un enlace local roto en E2 y ninguno en E3; se corrigió el E2 creando el documento. Los resultados históricos permanecen indicados como tales. Los informes finales y los videos siguen pendientes. El repositorio está publicado. Las ramas académicas `examen-2` y `examen-3` incorporan los cambios documentales auditados mediante avance rápido; las ramas `maintenance/*` se conservan como referencias de trazabilidad. Para la revisión del curso se deben utilizar las ramas académicas.

Tamaño final aproximado medido con `git ls-tree -rl HEAD` (sin contar `.git` ni copias no versionadas): E2 **15,512 MiB** y E3 **290,779 MiB**. La última actualización de este informe añade solo unos bytes. Los tamaños iniciales del árbol en disco fueron 15,57 y 291,64 MiB, afectados por finales de línea. No se pretende reducir el historial Git remoto eliminando archivos en un commit nuevo. No se hizo reescritura ni force push.
