# Presupuesto preliminar de incertidumbre

Alcance: errores de temperatura del aire RTD y NTC calibradas, en la trayectoria nominal con puerta cerrada y t=3600 s. La puerta estuvo cerrada más de 10 min. Las magnitudes analítica y Monte Carlo son errores de una lectura frente a Ta verdadera; en la práctica esa verdad se utiliza solo para evaluación. Esta comparación es instrumental y condicionada a Ta; no incluye la incertidumbre de los estados térmicos.

| Fuente | Distribución / parámetro | Unidad | Sorteo | Relación |
|---|---|---|---|---|
| Capacidades y conductancias térmicas | Uniforme ±10 % | J/K o W/K | Una vez por trayectoria | Fijos por trayectoria; no incluidos en esta comparación condicionada |
| Ambiente | Uniforme 23 a 27 | °C | Una vez por trayectoria | Fijo; no incluido en esta comparación condicionada |
| R0, R25 | Uniforme ±0,1 % | ohm | Una vez por trayectoria | Fijos en calibración y operación; independientes entre sensores |
| Alfa, beta | Uniforme ±0,5 % | K⁻¹, K | Una vez por trayectoria | Fijos en calibración y operación; independientes entre sensores |
| Sesgos RTD, NTC, pared | Uniforme ±0,3 | °C | Una vez por trayectoria | Fijos por canal; independientes entre canales |
| Ruido RTD, NTC, pared | Normal, σ = 0,15; 0,35; 0,20 | °C | Cada muestra | Independiente por muestra y canal; resistivos antes del divisor |
| Referencia de calibración | Normal, σ = 0,05 | °C | Una vez por baño | Común a todas las repeticiones y a ambos canales de ese baño; baños independientes |
| Cuantización ADC resistivos | Paso 3,3/65535 | V | Cada conversión | ADC determinista; aproximación analítica uniforme de medio código, independiente por conversión |
| Divisor, ADC y referencia eléctrica | Valores nominales de la separata | ohm, V | No se sortea | Referencia eléctrica común ideal; no se duplica su incertidumbre |

La referencia es Tref = Tbaño + error común; el baño simulado se supone exactamente en su consigna. Para ambos sensores se ajusta un polinomio afín de temperatura nominal reconstruida a referencia, con una media por baño y 20 lecturas independientes por sensor. El modelo se eligió antes de la validación; no usa parámetros reales sorteados. La validación usa −35, −25 y −15 °C solo para evaluar y compara con la verdad simulada. Los resultados no son datos experimentales ni incertidumbres de una calibración física.

El Jacobiano de diferencias centrales deriva los dos errores calibrados con respecto a parámetros, sesgos, cuatro referencias compartidas, errores medios de ruido y cuantización de cada baño, y ruido y cuantización de operación. Se usa Σy=JΣθJᵀ, con entradas sorteadas independientemente y la misma variable de referencia entrando a los dos canales: esta estructura conserva la covarianza común. La calibración y la operación comparten los mismos parámetros y sesgos de una realización. La aproximación lineal sustituye ADC por error uniforme y trata la media del ruido en temperatura reconstruida como aditiva en el punto nominal. No representa efectos no lineales altos, errores sistemáticos de modelo ni variación térmica.

| Contribución local estándar a RTD / NTC | RTD (°C) | NTC (°C) |
|---|---:|---:|
| Parámetros físicos del sensor | <0,000001 | 0,001204 |
| Sesgos fijos del sensor | <0,000001 | <0,000001 |
| Referencias de los cuatro baños | 0,025066 | 0,025066 |
| Ruido en lecturas de calibración | 0,016815 | 0,039234 |
| Ruido de operación | 0,150000 | 0,350000 |
| Cuantización de calibración | 0,000463 | 0,000037 |
| Cuantización de operación | 0,004133 | 0,000285 |
| Combinada, raíz de suma de varianzas | 0,153063 | 0,353085 |

La cancelación casi total de sesgos fijos en el Jacobiano corresponde al ajuste afín local con el mismo sensor en calibración y operación; no significa que las tolerancias y sesgos reales desaparezcan exactamente fuera del modelo linealizado. Los intervalos analíticos del 95 % usan ±1,96 desviaciones estándar (aproximación normal); los empíricos usan percentiles 2,5 y 97,5 de 100 errores. Ningún intervalo se recorta. Cien realizaciones producen percentiles inciertos y no demuestran convergencia ni cobertura. La campaña posterior debe evaluar 100, 200, 400 y hasta 800 trayectorias y métricas del examen.
