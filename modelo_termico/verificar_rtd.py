"""Validaciones de la cadena ideal RTD, incluyendo los datos térmicos."""
import csv
import math
import numpy as np
from rtd import R0, ALPHA, VREF, RLIM, ADC_MAX, CARPETA, medir, codigo_adc, reconstruir


def main():
    temperaturas = np.linspace(-50, -10, 40001)
    medidas = np.array([medir(float(t)) for t in temperaturas])
    r, v, codigo, v_rec, r_rec, t_rec = medidas.T
    # Comprobar ambas inversiones analógicas antes de cuantizar.
    r_analogica = RLIM * v / (VREF - v)
    assert np.max(np.abs(r_analogica - r)) < 1e-12
    assert np.max(np.abs((r_analogica/R0 - 1)/ALPHA - temperaturas)) < 1e-10
    assert np.all(np.diff(r) > 0) and np.all(np.diff(v) > 0)
    assert np.all(np.diff(codigo) >= 0) and np.all(np.diff(t_rec) >= 0)
    paso_v = VREF/ADC_MAX
    assert np.max(np.abs(v_rec-v)) <= paso_v/2 + 1e-14
    assert np.max(np.abs(t_rec-temperaturas)) < .01
    assert [codigo_adc(x) for x in (-1, 0, VREF, VREF+1)] == [0, 0, ADC_MAX, ADC_MAX]
    assert reconstruir(0) == (0., 0., -1/ALPHA)
    assert reconstruir(ADC_MAX)[0] == VREF and math.isinf(reconstruir(ADC_MAX)[2])
    for invalido in (-1, ADC_MAX+1, 1.5):
        try: reconstruir(invalido)
        except ValueError: pass
        else: raise AssertionError('Código inválido aceptado')
    try: medir(-300)
    except ValueError: pass
    else: raise AssertionError('Resistencia negativa aceptada')
    print(f'Paso ADC: {paso_v:.12g} V')
    print(f'Máximo error de cuantización en -50 a -10 °C: {np.max(np.abs(t_rec-temperaturas)):.9f} °C')
    for t in (-40, -25, -15):
        r, v, n, vr, rr, tr = medir(t)
        resolucion = reconstruir(n+1)[2] - reconstruir(n)[2]
        print(f'{t:3d} °C: R={r:.6f} ohm, V={v:.9f} V, ADC={n}, Trec={tr:.9f} °C, resolución={resolucion:.9f} °C/código')
    # Comparación con una referencia independiente de la consigna.
    r, v, n, _, _, tr = medir(-25)
    assert abs(r-90.375) < 1e-10 and abs(v-1.56658) < .00001 and n == 31111 and abs(tr-(-24.9977)) < .0001
    for nombre in ('cerrada', 'manual', 'aleatoria'):
        with (CARPETA/f'{nombre}.csv').open(newline='', encoding='utf-8') as f:
            origen = list(csv.DictReader(f))
        with (CARPETA/f'rtd_{nombre}.csv').open(newline='', encoding='utf-8') as f:
            salida = list(csv.DictReader(f))
        assert len(origen) == len(salida) == 4321
        for a, b in zip(origen, salida):
            assert float(a['tiempo_s']) == float(b['tiempo_s'])
            assert float(a['aire_C']) == float(b['aire_verdadero_C'])
            assert int(b['codigo_adc']) == medir(float(a['aire_C']))[2]
            assert abs(float(b['temperatura_reconstruida_C'])-float(a['aire_C'])) < .01
        print(f'{nombre}: {len(salida)} muestras integradas correctamente')
    print('Validaciones RTD aprobadas')


if __name__ == '__main__':
    main()
