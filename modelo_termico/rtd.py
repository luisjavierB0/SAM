"""RTD ideal y ADC: entrada de aire simulado en °C, resistencia en ohmios."""
import csv
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

R0, ALPHA, VREF, RLIM, ADC_MAX = 100., 0.00385, 3.3, 100., 65535
CARPETA = Path(__file__).resolve().parent / 'resultados'


def codigo_adc(voltaje):
    if not math.isfinite(voltaje):
        raise ValueError('La tensión debe ser finita')
    return round(ADC_MAX * min(VREF, max(0., voltaje)) / VREF)


def reconstruir(codigo):
    if not isinstance(codigo, (int, np.integer)) or not 0 <= codigo <= ADC_MAX:
        raise ValueError('El código ADC debe ser entero entre 0 y 65535')
    v = codigo * VREF / ADC_MAX
    if codigo == ADC_MAX:
        return v, math.inf, math.inf
    r = RLIM * v / (VREF - v)
    return v, r, (r / R0 - 1) / ALPHA


def medir(temperatura):
    if not math.isfinite(temperatura):
        raise ValueError('La temperatura debe ser finita')
    r = R0 * (1 + ALPHA * temperatura)
    if r < 0:
        raise ValueError('La RTD ideal no admite resistencia negativa')
    v = VREF * r / (RLIM + r)
    n = codigo_adc(v)
    return r, v, n, *reconstruir(n)


def main():
    for escenario in ('cerrada', 'manual', 'aleatoria'):
        fuente = CARPETA / f'{escenario}.csv'
        with fuente.open(newline='', encoding='utf-8') as f:
            muestras = list(csv.DictReader(f))
        filas = [(float(m['tiempo_s']), float(m['aire_C']), *medir(float(m['aire_C']))) for m in muestras]
        with (CARPETA / f'rtd_{escenario}.csv').open('w', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            w.writerow(['tiempo_s', 'aire_verdadero_C', 'resistencia_ohm', 'tension_analogica_V',
                        'codigo_adc', 'tension_reconstruida_V', 'resistencia_reconstruida_ohm', 'temperatura_reconstruida_C'])
            w.writerows(filas)
        if escenario == 'manual':
            datos = np.array(filas)
            fig, (ax, error) = plt.subplots(2, 1, figsize=(10, 6), sharex=True, constrained_layout=True)
            ax.plot(datos[:, 0]/3600, datos[:, 1], label='Aire verdadero', linewidth=1.5)
            ax.plot(datos[:, 0]/3600, datos[:, 7], '--', label='RTD reconstruida', linewidth=1)
            ax.set_ylabel('Temperatura (°C)'); ax.legend()
            error.plot(datos[:, 0]/3600, datos[:, 7]-datos[:, 1], linewidth=.7)
            error.set_ylabel('Error RTD (°C)'); error.set_xlabel('Tiempo (h)')
            for panel in (ax, error): panel.grid(alpha=.3)
            fig.suptitle('RTD ideal: apertura manual de 60 s a la hora 2')
            fig.savefig(CARPETA / 'rtd_manual.png', dpi=160)
            plt.close(fig)
        print(f'{escenario}: {len(filas)} muestras -> rtd_{escenario}.csv')


if __name__ == '__main__':
    main()
