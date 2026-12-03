"""Pruebas reproducibles de la instrumentación no ideal."""
import csv
import hashlib
import math
import numpy as np
from instrumentacion import (CARPETA, ADC_MAX, SIGMAS, sortear_parametros, ruido_muestras,
                            cadena, procesar)


def main():
    p = sortear_parametros()
    assert p == sortear_parametros() and p != sortear_parametros(42003)
    # Sorteos auxiliares para comprobar rangos y momentos, no una campaña térmica Monte Carlo.
    sorteos = [sortear_parametros(i) for i in range(5000)]
    for clave, nominal, fraccion in [('r0', 100, .001), ('alpha', .00385, .005), ('r25', 10000, .001), ('beta', 3950, .005)]:
        x = np.array([s[clave] for s in sorteos])/nominal - 1
        assert np.max(np.abs(x)) <= fraccion and abs(np.mean(x)) < fraccion*.04
        assert abs(np.std(x) - fraccion/np.sqrt(3)) < fraccion*.04
    for i in range(3):
        x = np.array([s['sesgos_C'][i] for s in sorteos])
        assert np.max(np.abs(x)) <= .3 and abs(np.mean(x)) < .012
    ruidos = np.array(ruido_muestras(4321))
    assert np.array_equal(ruidos, ruido_muestras(4321))
    assert not np.array_equal(ruidos, ruido_muestras(4321, 42003))
    for i, sigma in enumerate(SIGMAS):
        x = ruidos[:, i]
        assert abs(x.mean()) < .06*sigma and abs(x.std()/sigma-1) < .04
        assert abs(np.corrcoef(x[:-1], x[1:])[0, 1]) < .06
    corr = np.corrcoef(ruidos.T)
    assert np.max(np.abs(corr-np.eye(3))) < .06
    print('Ruido: medias', ruidos.mean(axis=0), 'desviaciones', ruidos.std(axis=0))
    print('Correlaciones entre canales:', corr[np.triu_indices(3, 1)])
    nominal = {'r0': 100., 'alpha': .00385, 'r25': 10000., 'beta': 3950., 'sesgos_C': [0, 0, 0]}
    alterado = dict(nominal, r0=100.1, r25=10010.)
    for sensor in ('rtd', 'ntc'):
        assert abs(cadena(-25, alterado, sensor)[3]-cadena(-25, nominal, sensor)[3]) > .005
    for sensor, temp, codigo in [('rtd', -1/.00385+1e-7, 0), ('rtd', 1e10, ADC_MAX), ('ntc', 1e12, 0), ('ntc', -265, ADC_MAX)]:
        salida = cadena(temp, nominal, sensor)
        assert salida[2] == codigo and math.isnan(salida[3])
    for sensor in ('rtd', 'ntc'):
        try: cadena(float('nan'), nominal, sensor)
        except ValueError: pass
        else: raise AssertionError('Se aceptó temperatura inválida')
    for escenario in ('cerrada', 'manual', 'aleatoria'):
        ruta = CARPETA/f'{escenario}.csv'
        ideal = CARPETA/f'mediciones_ideales_{escenario}.csv'
        antes = [hashlib.sha256(x.read_bytes()).hexdigest() for x in (ruta, ideal)]
        with ruta.open(newline='', encoding='utf-8') as f: muestras = list(csv.DictReader(f))
        with (CARPETA/f'mediciones_no_ideales_{escenario}.csv').open(newline='', encoding='utf-8') as f: generado = list(csv.DictReader(f))
        calculado = procesar(muestras, p, ruidos)
        assert len(calculado) == len(generado) == 4321
        for original, fila, escrita, ruido in zip(muestras, calculado, generado, ruidos):
            assert tuple(map(float, (original['tiempo_s'], original['aire_C'], original['producto_C'], original['pared_C']))) == fila[:4]
            assert abs((fila[12]-fila[3])-p['sesgos_C'][2]-ruido[2]) < 1e-12
            assert np.allclose(np.array(fila), np.array(list(escrita.values()), dtype=float), rtol=0, atol=0)
        # Con ruido nulo y temperatura constante, el sesgo y sus efectos persisten por toda la trayectoria.
        constantes = [dict(tiempo_s=i, aire_C=-25, producto_C=-25, pared_C=-20) for i in range(8)]
        sin_ruido = procesar(constantes, p, [[0, 0, 0]]*8)
        assert all(fila[4:] == sin_ruido[0][4:] for fila in sin_ruido)
        assert any(abs(fila[7]-fila[1]) > .01 for fila in calculado)
        assert antes == [hashlib.sha256(x.read_bytes()).hexdigest() for x in (ruta, ideal)]
        print(f'{escenario}: {len(calculado)} muestras, reproducción exacta y entradas inalteradas')
    print('Tolerancias, sesgos, ruido, reconstrucción nominal y saturación: aprobados')


if __name__ == '__main__':
    main()
