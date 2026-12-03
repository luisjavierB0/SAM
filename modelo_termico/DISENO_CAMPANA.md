# Diseño congelado antes de las semillas de prueba

- Desarrollo: semillas 610000–610099; prueba: 710000–710799. Subconjuntos de prueba anidados: primeros 100, 200, 400 y 800.
- Escenarios: nominal, sello duplicado, falla 4–6 h y mejora de medición con las mismas trayectorias nominales. En cada índice se comparten parámetros, puertas y ruidos entre alternativas.
- Mejora elegida antes de prueba: promediar cuatro lecturas independientes de NTC por instante, manteniendo el mismo sensor y calibración. El presupuesto previo identifica el ruido NTC (σ=0,35 °C) como principal contribución. El primer canal de ruido es común con NTC base; las otras tres lecturas son nuevas. No reduce incertidumbre sistemática compartida.
- Intervalos de error de RTD y NTC: percentiles 2,5 y 97,5 de errores calibrados de las muestras estables de desarrollo. Se fijan antes de prueba. Para medición m y errores e=m−Ta, el intervalo para Ta es [m−p97,5; m−p2,5]. El intervalo no utiliza la verdad de prueba.
- La condición estable requiere puerta cerrada durante al menos 600 s. La medición de pared se informa respecto a Tw sin atribuirle el intervalo de aire; no se calibra en esta etapa.
- Excursión: al menos una muestra de integración con Tp fuera de [-50,-15] °C; tiempo fuera se integra en segundos. Recuperación de falla: tras las 6 h, primera entrada de Tp al intervalo anterior a la falla (±0,5 °C del valor a las 4 h) y permanencia durante 10 min; se reporta no observada cuando no sucede antes de 12 h. El rango elegido es un criterio operativo de retorno, no el intervalo de conservación.
