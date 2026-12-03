"""Pruebas NTC ideal y correspondencia de las tres mediciones."""
import csv
import math
import numpy as np
from ntc import R25, BETA, RLIM_NTC, VREF, ADC_MAX, CARPETA, medir_ntc, reconstruir_ntc
from rtd import codigo_adc


def main():
    temperaturas = np.linspace(-50, -10, 40001)
    datos = np.array([medir_ntc(float(t)) for t in temperaturas])
    r, v, codigo, vr, rr, tr = datos.T
    r_analogica = RLIM_NTC * v / (VREF-v)
    t_analogica = 1/(1/298.15 + np.log(r_analogica/R25)/BETA)-273.15
    assert np.max(np.abs(r_analogica/r-1)) < 1e-14
    assert np.max(np.abs(t_analogica-temperaturas)) < 1e-10
    assert np.all(np.diff(r) < 0) and np.all(np.diff(v) < 0)
    assert np.all(np.diff(codigo) <= 0) and np.all(np.diff(tr) >= 0)
    assert np.max(np.abs(vr-v)) <= VREF/ADC_MAX/2 + 1e-14
    error = np.max(np.abs(tr-temperaturas))
    assert error < .01
    assert [codigo_adc(v) for v in (-1, 0, VREF, VREF+1)] == [0, 0, ADC_MAX, ADC_MAX]
    assert reconstruir_ntc(0)[:2] == (0., 0.) and math.isnan(reconstruir_ntc(0)[2])
    assert math.isinf(reconstruir_ntc(ADC_MAX)[1]) and math.isnan(reconstruir_ntc(ADC_MAX)[2])
    for invalido in (-1, ADC_MAX+1, 1.5):
        try: reconstruir_ntc(invalido)
        except ValueError: pass
        else: raise AssertionError('Código inválido aceptado')
    for invalida in (-273.15, -300, math.nan, math.inf, -273.149999):
        try: medir_ntc(invalida)
        except ValueError: pass
        else: raise AssertionError('Temperatura inválida aceptada')
    for temp, referencia_r, referencia_v, referencia_n in [(-40, 401859.72, 2.642446, 52477), (-25, 144316.94, 1.949295, 38711), (-15, 77898.11, 1.445006, 28696)]:
        resistencia, voltaje, n, _, _, reconstruida = medir_ntc(temp)
        assert abs(resistencia-referencia_r) < .01 and abs(voltaje-referencia_v) < .000001 and n == referencia_n
        print(f'{temp} °C: R={resistencia:.5f} ohm; V={voltaje:.9f} V; ADC={n}; Trec={reconstruida:.9f} °C')
    print(f'Error máximo de cuantización NTC (-50 a -10 °C): {error:.9f} °C')
    for escenario in ('cerrada', 'manual', 'aleatoria'):
        def leer(nombre):
            with (CARPETA/nombre).open(newline='', encoding='utf-8') as f:
                return list(csv.DictReader(f))
        fuente = leer(f'{escenario}.csv')
        rtd = leer(f'rtd_{escenario}.csv')
        integrado = leer(f'mediciones_ideales_{escenario}.csv')
        assert len(fuente) == len(rtd) == len(integrado) == 4321
        for a, b, c in zip(fuente, rtd, integrado):
            assert float(a['tiempo_s']) == float(b['tiempo_s']) == float(c['tiempo_s'])
            for original, resultado in (('aire_C', 'aire_verdadero_C'), ('producto_C', 'producto_verdadero_C'), ('pared_C', 'pared_verdadera_C'), ('pared_C', 'pared_medida_C')):
                assert float(a[original]) == float(c[resultado])
            for anterior, nuevo in (('resistencia_ohm', 'rtd_resistencia_ohm'), ('tension_analogica_V', 'rtd_tension_V'), ('codigo_adc', 'rtd_codigo_adc'), ('temperatura_reconstruida_C', 'rtd_temperatura_C')):
                assert float(b[anterior]) == float(c[nuevo])
            ntc = medir_ntc(float(a['aire_C']))
            assert int(c['ntc_codigo_adc']) == ntc[2]
            assert float(c['ntc_resistencia_ohm']) == ntc[0] and float(c['ntc_tension_V']) == ntc[1]
            assert float(c['ntc_temperatura_C']) == ntc[5]
        print(f'{escenario}: {len(integrado)} muestras y tres canales verificados')
    print('Validaciones NTC e integración aprobadas')


if __name__ == '__main__':
    main()
