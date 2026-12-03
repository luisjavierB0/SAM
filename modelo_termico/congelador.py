"""Modelo térmico nominal: segundos, °C, W térmicos y J/K."""
import csv
import random
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

DURACION = 12 * 3600
INICIAL = np.array([-25., -25., -20.45])


def derivada(x, puerta, frio):
    a, p, w = x
    return np.array([(8*(w-a) + 3*(p-a) + (0.15+12*puerta)*(25-a) - frio)/6000,
                     3*(a-p)/60000, (0.8*(25-w)+8*(a-w))/30000])


def avanzar(x, puerta, frio, paso):
    k1 = derivada(x, puerta, frio)
    k2 = derivada(x + paso*k1/2, puerta, frio)
    k3 = derivada(x + paso*k2/2, puerta, frio)
    k4 = derivada(x + paso*k3, puerta, frio)
    return x + paso*(k1 + 2*k2 + 2*k3 + k4)/6


def termostato(a, encendido):
    if a >= -24:
        return True
    if a <= -26:
        return False
    return encendido


def aperturas_aleatorias(semilla, duracion=DURACION):
    rng = random.Random(semilla)
    eventos = []
    inicio = rng.expovariate(0.5/3600)
    while inicio < duracion:
        fin = inicio + rng.uniform(20, 90)
        eventos.append((inicio, fin))
        inicio = fin + rng.expovariate(0.5/3600)
    return eventos


def simular(eventos=(), dt=1.0, duracion=DURACION):
    if dt not in (0.5, 1.0) or duracion % dt:
        raise ValueError('Use dt de 1 o 0.5 s y una duración múltiplo del paso')
    pasos = int(duracion/dt)
    x = INICIAL.copy()
    salida = np.empty((pasos+1, 6))
    encendido = False
    indice = 0
    for k in range(pasos+1):
        t = k*dt
        while indice < len(eventos) and t >= eventos[indice][1]:
            indice += 1
        puerta = int(indice < len(eventos) and eventos[indice][0] <= t < eventos[indice][1])
        encendido = termostato(x[0], encendido)
        frio = 250 if encendido else 0
        salida[k] = (t, *x, puerta, frio)
        if k < pasos:
            # Dividir el paso en eventos de puerta y cruces localizados por bisección.
            actual, fin_paso = t, t + dt
            while actual < fin_paso - 1e-10:
                while indice < len(eventos) and actual >= eventos[indice][1] - 1e-10:
                    indice += 1
                puerta = int(indice < len(eventos) and eventos[indice][0] <= actual + 1e-10 < eventos[indice][1])
                frontera = fin_paso
                if indice < len(eventos):
                    frontera = min(frontera, eventos[indice][1] if puerta else eventos[indice][0])
                frio = 250 if encendido else 0
                intervalo = frontera - actual
                siguiente = avanzar(x, puerta, frio, intervalo)
                umbral = -26 if encendido else -24
                cambia = siguiente[0] <= umbral if encendido else siguiente[0] >= umbral
                if cambia:
                    bajo, alto = 0., intervalo
                    for _ in range(30):
                        medio = (bajo + alto)/2
                        aire = avanzar(x, puerta, frio, medio)[0]
                        cruzo = aire <= umbral if encendido else aire >= umbral
                        if cruzo: alto = medio
                        else: bajo = medio
                    intervalo = alto
                    siguiente = avanzar(x, puerta, frio, intervalo)
                    encendido = not encendido
                x = siguiente
                actual += intervalo
    return salida


def main():
    carpeta = Path(__file__).resolve().parent / 'resultados'
    carpeta.mkdir(exist_ok=True)
    eventos = {'cerrada': [], 'manual': [(7200, 7260)], 'aleatoria': aperturas_aleatorias(101)}
    fig, axes = plt.subplots(3, 1, figsize=(10, 9), sharex=True, constrained_layout=True)
    for nombre, puertas in eventos.items():
        datos = simular(puertas)
        with (carpeta / f'{nombre}.csv').open('w', newline='', encoding='utf-8') as f:
            w = csv.writer(f); w.writerow(['tiempo_s', 'aire_C', 'producto_C', 'pared_C', 'puerta', 'frio_W'])
            w.writerows(datos[::10])
        for i, etiqueta in enumerate(('Aire', 'Producto', 'Pared'), start=1):
            axes[0].plot(datos[::10, 0]/3600, datos[::10, i], label=f'{nombre}: {etiqueta}')
        if nombre == 'manual':
            manual = datos
        if nombre == 'cerrada':
            cerrada = datos
        if nombre == 'aleatoria':
            axes[2].step(datos[::10, 0]/3600, datos[::10, 4], where='post', label='Puerta aleatoria')
            axes[2].step(datos[::10, 0]/3600, datos[::10, 5]/250, where='post', alpha=.6, label='Refrigeración')
    axes[0].set_ylabel('Temperatura (°C)'); axes[0].legend(ncol=3, fontsize=7)
    for i, etiqueta in enumerate(('Aire', 'Producto', 'Pared'), start=1):
        axes[1].plot(manual[::10, 0]/3600, (manual-cerrada)[::10, i], label=etiqueta)
    axes[1].set_ylabel('Manual − cerrada (°C)'); axes[1].legend()
    axes[2].set_ylabel('Estado (0 / 1)'); axes[2].set_xlabel('Tiempo (h)'); axes[2].legend()
    for ax in axes: ax.grid(alpha=.3)
    fig.savefig(carpeta / 'comportamiento.png', dpi=160)
    plt.close(fig)
    with (carpeta / 'eventos_aleatorios.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['inicio_s', 'fin_s']); w.writerows(eventos['aleatoria'])
    print('Resultados:', carpeta, '| Semilla: 101 | Aperturas:', len(eventos['aleatoria']))


if __name__ == '__main__':
    main()
