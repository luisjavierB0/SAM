"""Instrumentación no ideal sobre trayectorias térmicas existentes."""
import csv
import json
import math
import random

import matplotlib.pyplot as plt
import numpy as np
from rtd import CARPETA, VREF, ADC_MAX, codigo_adc, reconstruir
from ntc import reconstruir_ntc

SEMILLA_PARAMETROS = 42001
SEMILLA_RUIDO = 42002
SIGMAS = (0.15, 0.35, 0.20)


def sortear_parametros(semilla=SEMILLA_PARAMETROS):
    rng = random.Random(semilla)
    return {'r0': 100*rng.uniform(.999, 1.001), 'alpha': .00385*rng.uniform(.995, 1.005),
            'r25': 10000*rng.uniform(.999, 1.001), 'beta': 3950*rng.uniform(.995, 1.005),
            'sesgos_C': [rng.uniform(-.3, .3) for _ in range(3)]}


def ruido_muestras(n, semilla=SEMILLA_RUIDO):
    rng = random.Random(semilla)
    return [[rng.gauss(0, sigma) for sigma in SIGMAS] for _ in range(n)]


def cadena(temperatura, parametros, sensor):
    if not math.isfinite(temperatura) or temperatura <= -273.15:
        raise ValueError('Temperatura inválida')
    if sensor == 'rtd':
        resistencia = parametros['r0']*(1 + parametros['alpha']*temperatura)
        limite = 100.
    elif sensor == 'ntc':
        try:
            resistencia = parametros['r25']*math.exp(parametros['beta']*(1/(temperatura+273.15)-1/298.15))
        except OverflowError as exc:
            raise ValueError('Resistencia fuera del rango numérico') from exc
        limite = 100000.
    else:
        raise ValueError('Sensor desconocido')
    if not math.isfinite(resistencia) or resistencia <= 0:
        raise ValueError('Resistencia inválida')
    tension = VREF/(1 + limite/resistencia)
    codigo = codigo_adc(tension)
    if codigo in (0, ADC_MAX):
        temperatura_rec = math.nan
    else:
        temperatura_rec = (reconstruir(codigo) if sensor == 'rtd' else reconstruir_ntc(codigo))[2]
    return resistencia, tension, codigo, temperatura_rec


def procesar(muestras, parametros, ruidos):
    if len(muestras) != len(ruidos):
        raise ValueError('El número de muestras y ruidos debe coincidir')
    sesgos = parametros['sesgos_C']
    filas = []
    for m, ruido in zip(muestras, ruidos):
        tiempo, aire, producto, pared = (float(m[k]) for k in ('tiempo_s', 'aire_C', 'producto_C', 'pared_C'))
        rtd = cadena(aire + sesgos[0] + ruido[0], parametros, 'rtd')
        ntc = cadena(aire + sesgos[1] + ruido[1], parametros, 'ntc')
        filas.append((tiempo, aire, producto, pared, *rtd, *ntc, pared + sesgos[2] + ruido[2]))
    return filas


def main():
    parametros = sortear_parametros()
    resumen = {'semilla_parametros': SEMILLA_PARAMETROS, 'semilla_ruido': SEMILLA_RUIDO,
               'parametros_reales': parametros, 'ruido_sigma_C': dict(zip(('RTD', 'NTC', 'pared'), SIGMAS)),
               'escenarios': {}}
    nombres = ['tiempo_s', 'aire_verdadero_C', 'producto_verdadero_C', 'pared_verdadera_C',
               'rtd_resistencia_ohm', 'rtd_tension_V', 'rtd_codigo_adc', 'rtd_temperatura_C',
               'ntc_resistencia_ohm', 'ntc_tension_V', 'ntc_codigo_adc', 'ntc_temperatura_C', 'pared_medida_C']
    for escenario in ('cerrada', 'manual', 'aleatoria'):
        with (CARPETA/f'{escenario}.csv').open(newline='', encoding='utf-8') as f:
            muestras = list(csv.DictReader(f))
        with (CARPETA/f'mediciones_ideales_{escenario}.csv').open(newline='', encoding='utf-8') as f:
            ideales = list(csv.DictReader(f))
        filas = procesar(muestras, parametros, ruido_muestras(len(muestras)))
        with (CARPETA/f'mediciones_no_ideales_{escenario}.csv').open('w', newline='', encoding='utf-8') as f:
            w = csv.writer(f); w.writerow(nombres); w.writerows(filas)
        datos = np.asarray(filas)
        resumen['escenarios'][escenario] = {}
        for nombre, col, verdad, ideal in [('RTD', 7, 1, 'rtd_temperatura_C'), ('NTC', 11, 1, 'ntc_temperatura_C'), ('pared', 12, 3, 'pared_medida_C')]:
            dif = datos[:, col] - datos[:, verdad]
            dif_ideal = np.array([float(x[ideal]) for x in ideales]) - datos[:, verdad]
            validos = np.isfinite(dif)
            resumen['escenarios'][escenario][nombre] = {
                'muestras_validas': int(validos.sum()), 'muestras_invalidas': int((~validos).sum()),
                'error_medio_C': float(np.mean(dif[validos])) if validos.any() else None,
                'desviacion_error_C': float(np.std(dif[validos])) if validos.any() else None,
                'rmse_C': float(np.sqrt(np.mean(dif[validos]**2))) if validos.any() else None,
                'rmse_ideal_C': float(np.sqrt(np.mean(dif_ideal**2)))}
        fig, ejes = plt.subplots(3, 1, figsize=(10, 8), sharex=True, constrained_layout=True)
        for eje, canal, verdad, titulo in zip(ejes, (7, 11, 12), (1, 1, 3), ('RTD: aire', 'NTC: aire', 'Pared')):
            eje.plot(datos[:, 0]/3600, datos[:, verdad], label='Temperatura verdadera', lw=1.2)
            eje.plot(datos[:, 0]/3600, datos[:, canal], label='Medición no ideal', lw=.6, alpha=.7)
            eje.set_ylabel('°C'); eje.set_title(titulo); eje.grid(alpha=.3); eje.legend(loc='upper right')
        ejes[-1].set_xlabel('Tiempo (h)')
        fig.suptitle(f'Instrumentación no ideal: {escenario}')
        fig.savefig(CARPETA/f'mediciones_no_ideales_{escenario}.png', dpi=150)
        plt.close(fig)
        print(f'{escenario}: {len(filas)} muestras')
    with (CARPETA/'resumen_instrumentacion_no_ideal.json').open('w', encoding='utf-8') as f:
        json.dump(resumen, f, ensure_ascii=False, indent=2, allow_nan=False)
    print('Parámetros:', parametros)


if __name__ == '__main__':
    main()
