# SAM 2026-2

- Conservar los documentos y simulador originales; no publicar sin autorización.
- Un repositorio: trabajar en `examen-2`; crear `examen-3` después de estabilizar E2.
- Código sencillo, verificable y reproducible; documentar semillas y distinguir simulación de experimento real.
- E2: usar balances y parámetros de la separata, verificar pasos de 1 y 0.5 s; después desarrollar medición, calibración e incertidumbre.
- E3: comparar Kalman lineal y partículas bootstrap con las mismas mediciones, sin usar la verdad de producto para actualizar; manejar datos ausentes, 200 y 1000 partículas y cuatro escenarios. Decisión de simulador pendiente.
- Las rúbricas adjuntas y la actividad de sesión 08 no se encontraron en los materiales suministrados; no inventar criterios.
- No generar informes definitivos ni guiones todavía.
- WP-02: RTD ideal aplicada al aire muestreado; saturación ADC superior implica inversión singular, no temperatura finita. Las demás etapas de instrumentación siguen pendientes.
- WP-03: NTC ideal y pared ideal completan los tres canales; los códigos ADC extremos NTC producen temperatura inválida (NaN), no una temperatura finita.
- WP-04: parámetros y sesgos instrumentales fijos por trayectoria, ruido independiente por muestra antes del divisor resistivo; reconstrucción nominal. Pared: Tw + sesgo + ruido. Calibración y referencia común por baño siguen pendientes.
- Calibración: baños de ajuste -40, -30, -20, -10 °C; validación independiente -35, -25, -15 °C. Referencia común por baño σ=0,05 °C; no usar parámetros físicos reales en el ajuste. El Monte Carlo inicial de 100 es instrumental y condicionado a una trayectoria térmica nominal.
- Campaña E2: diseño y semillas fijados en DISENO_CAMPANA.md; resultados y límites en RESUMEN_CAMPANA.md. Las 800 realizaciones no prueban probabilidad nula ni convergencia de eventos raros. E3 requiere exportar mediciones y verdad por separado.
- E3 inicial: gemelo propio, observables y verdad separados; Kalman y PF bootstrap comparten modelo e información. La cobertura PF de desarrollo semilla 101 es deficiente y debe investigarse antes de conclusiones; no usar verdad para actualizar ni ajustar con semillas de prueba.
- Campaña E3: configuración congelada en DISENO_CAMPANA.md; resultados en RESUMEN_CAMPANA.md. PF 200 y 1000 presentan subcobertura incluso en el ensayo gaussiano; KF también falla cobertura con el gemelo. No presentar incertidumbres como validadas ni ajustar con semillas de prueba 201–205 ya reveladas.
- Cierre E3: configuración congelada antes de 301–305 en DISENO_CIERRE.md; percentiles PF por inversa de CDF empírica ponderada. Las coberturas siguen bajas; ver RESUMEN_CIERRE.md y no presentar incertidumbres como validadas. Estrés semilla 909 es no oficial y se conserva separado.
- Optimización final E3: candidato congelado antes de 401–405 en ef57aa6; no superó criterio por deterioro de PF200 en falla. `filtrar` y CLI mantienen por defecto `modelo=original`; `media_y_q` queda solo como diagnóstico explícito. No ajustar con 401–405 ya examinadas. Ver RESUMEN_OPTIMIZACION.md.
