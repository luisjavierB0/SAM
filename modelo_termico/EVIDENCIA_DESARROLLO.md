# Evidencia de desarrollo y correcciones

- Primera etapa térmica: la comparación de Euler de 1 y 0,5 s en lazo cerrado mostró hasta aproximadamente 2 °C de diferencia puntual por desfase de ciclos. La localización de cruces con Euler redujo la diferencia máxima del caso cerrado a aproximadamente 0,70 °C, aún superior al criterio inicial de 0,1 °C. Se cambió a RK4 con localización de eventos; las comprobaciones reproducibles actuales están en `resultados/registro_pruebas.txt`.
- En la primera ejecución de las pruebas térmicas, la consola Windows rechazó el carácter Unicode del signo menos. Se sustituyó por el guion compatible en el mensaje de prueba y se ejecutaron de nuevo.
- En WP-02 y WP-03 se contrastaron las referencias numéricas proporcionadas para RTD y NTC; los detalles de las comprobaciones actuales se encuentran en el registro de pruebas.
- En WP-04 se probaron de forma explícita las saturaciones, las distribuciones y la reconstrucción nominal con parámetros reales perturbados. En los tres escenarios generados no se observaron saturaciones.
- Calibración: 20 muestras por baño, referencias compartidas, baños de validación independientes y semillas en el resumen JSON. La comparación analítica usa una linealización sin cuantización explícita más un término uniforme equivalente; Monte Carlo usa el ADC cuantizado. Se trata de una primera comparación instrumental, no de la campaña térmica final.

Este registro resume observaciones conocidas; no pretende reconstruir commits ni atribuir contribuciones históricas individuales.
- Campaña: se incorporó un integrador vectorizado RK2 con interpolación de eventos para hacer viables 800 trayectorias; las diferencias frente a RK4 y a 0,5 s se conservan en los registros de pruebas. Una inspección de eventos descubrió el caso potencial de dos aperturas en un paso: se añadió un rechazo explícito y se verificó que no aparece en las 900 semillas de esta campaña.
