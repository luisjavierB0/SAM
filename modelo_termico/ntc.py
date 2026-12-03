"""NTC ideal y combinación con los canales RTD y pared del congelador."""
import csv
import math

import matplotlib.pyplot as plt
import numpy as np
from rtd import CARPETA, VREF, ADC_MAX, codigo_adc, medir as medir_rtd

R25, BETA, RLIM_NTC = 10000., 3950., 100000.


def reconstruir_ntc(codigo):
    if not isinstance(codigo, (int, np.integer)) or not 0 <= codigo <= ADC_MAX:
        raise ValueError('El código ADC debe ser entero entre 0 y 65535')
    voltaje = codigo * VREF / ADC_MAX
    if codigo == 0:
        return voltaje, 0., math.nan
    if codigo == ADC_MAX:
        return voltaje, math.inf, math.nan
    resistencia = RLIM_NTC * voltaje / (VREF - voltaje)
    inversa_kelvin = 1/298.15 + math.log(resistencia/R25)/BETA
    temperatura = 1/inversa_kelvin - 273.15 if inversa_kelvin > 0 else math.nan
    return voltaje, resistencia, temperatura


def medir_ntc(temperatura):
    if not math.isfinite(temperatura) or temperatura <= -273.15:
        raise ValueError('La temperatura debe ser finita y superior a cero absoluto')
    exponente = BETA * (1/(temperatura + 273.15) - 1/298.15)
    try:
        resistencia = R25 * math.exp(exponente)
    except OverflowError as exc:
        raise ValueError('Resistencia fuera del rango numérico') from exc
    if not math.isfinite(resistencia) or resistencia <= 0:
        raise ValueError('Resistencia NTC no válida')
    # Esta forma evita desbordamiento en el numerador para resistencias grandes.
    voltaje = VREF / (1 + RLIM_NTC / resistencia)
    codigo = codigo_adc(voltaje)
    return resistencia, voltaje, codigo, *reconstruir_ntc(codigo)


def main():
    for escenario in ('cerrada', 'manual', 'aleatoria'):
        with (CARPETA / f'{escenario}.csv').open(newline='', encoding='utf-8') as f:
            muestras = list(csv.DictReader(f))
        filas = []
        for muestra in muestras:
            tiempo, aire, producto, pared = (float(muestra[k]) for k in ('tiempo_s', 'aire_C', 'producto_C', 'pared_C'))
            rtd = medir_rtd(aire)
            ntc = medir_ntc(aire)
            filas.append((tiempo, aire, producto, pared, *rtd[:3], rtd[5], *ntc[:3], ntc[5], pared))
        with (CARPETA / f'mediciones_ideales_{escenario}.csv').open('w', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            w.writerow(['tiempo_s', 'aire_verdadero_C', 'producto_verdadero_C', 'pared_verdadera_C',
                        'rtd_resistencia_ohm', 'rtd_tension_V', 'rtd_codigo_adc', 'rtd_temperatura_C',
                        'ntc_resistencia_ohm', 'ntc_tension_V', 'ntc_codigo_adc', 'ntc_temperatura_C', 'pared_medida_C'])
            w.writerows(filas)
        if escenario == 'manual':
            datos = np.array(filas)
            fig, ejes = plt.subplots(3, 1, figsize=(10, 8), sharex=True, constrained_layout=True)
            ejes[0].plot(datos[:, 0]/3600, datos[:, 1], label='Aire verdadero')
            ejes[0].plot(datos[:, 0]/3600, datos[:, 7], '--', label='RTD', linewidth=1)
            ejes[0].plot(datos[:, 0]/3600, datos[:, 11], ':', label='NTC', linewidth=1)
            ejes[0].set_ylabel('Aire (°C)'); ejes[0].legend()
            ejes[1].plot(datos[:, 0]/3600, datos[:, 3], label='Pared verdadera')
            ejes[1].plot(datos[:, 0]/3600, datos[:, 12], '--', label='Pared medida')
            ejes[1].set_ylabel('Pared (°C)'); ejes[1].legend()
            ejes[2].plot(datos[:, 0]/3600, datos[:, 7]-datos[:, 1], label='RTD', linewidth=.6)
            ejes[2].plot(datos[:, 0]/3600, datos[:, 11]-datos[:, 1], label='NTC', linewidth=.6, alpha=.7)
            ejes[2].set_ylabel('Error de aire (°C)'); ejes[2].set_xlabel('Tiempo (h)'); ejes[2].legend()
            for eje in ejes: eje.grid(alpha=.3)
            fig.suptitle('Instrumentación ideal: apertura manual a las 2 h')
            fig.savefig(CARPETA / 'mediciones_ideales_manual.png', dpi=160)
            plt.close(fig)
        print(f'{escenario}: {len(filas)} muestras integradas')


if __name__ == '__main__':
    main()
