"""Comprobaciones de calibración y propagación de incertidumbre."""
import csv
import math
import random
import numpy as np
from calibracion import CAL, VAL, N, NOMINAL, CARPETA, registrar_banos, ajustar, propagacion, error_local, realizaciones
from instrumentacion import sortear_parametros


def main():
    p = sortear_parametros(); a = registrar_banos(p, CAL, random.Random(51001))
    assert np.array_equal(a, registrar_banos(p, CAL, random.Random(51001)))
    for t in CAL:
        registros = a[a[:, 0] == t]
        assert len(registros) == N and len(set(registros[:, 1])) == 1
    coef = ajustar(a)
    validacion = registrar_banos(p, VAL, random.Random(42))
    assert set(a[:, 0]).isdisjoint(set(validacion[:, 0]))
    try: ajustar(np.vstack((a, validacion)))
    except ValueError: pass
    else: raise AssertionError('Se aceptaron baños de validación en el ajuste')
    # La salida del ajuste sólo recibe lecturas nominales y referencias, no parámetros físicos.
    assert np.array_equal(coef, ajustar(a.copy()))
    with (CARPETA/'cerrada.csv').open(newline='',encoding='utf-8') as f: filas=list(csv.DictReader(f))
    previo = [x for x in filas if 3000 <= float(x['tiempo_s']) <= 3600]
    assert len(previo) == 61 and all(float(x['puerta']) == 0 for x in previo)
    t = float(previo[-1]['aire_C'])
    J, desv, cov = propagacion(t)
    assert np.linalg.eigvalsh(cov).min() >= -1e-12
    assert np.allclose(cov, (J*desv)@(J*desv).T)
    assert cov[0,1] > 0 and np.allclose(cov[0,1], sum((J[0,6:10]*desv[6:10])*(J[1,6:10]*desv[6:10])), atol=1e-12)
    for i in (0, 1, 6, 10, 18, 29):
        d=np.zeros(30); d[i]=desv[i]*.0005
        derivada=(error_local(d,t)-error_local(-d,t))/(2*d[i])
        assert np.allclose(derivada,J[:,i],rtol=1e-3,atol=1e-6)
    mc=realizaciones(t); assert np.array_equal(mc,realizaciones(t))
    assert mc.shape == (100,2) and np.isfinite(mc).all()
    sigma=np.sqrt(np.diag(cov)); std=mc.std(axis=0,ddof=1)
    assert np.all(np.abs(std/sigma-1) < .25)
    for i in range(2):
        assert 1.96*sigma[i] > sigma[i]
    for escenario in ('cerrada','manual','aleatoria'):
        with (CARPETA/f'mediciones_no_ideales_{escenario}.csv').open(newline='',encoding='utf-8') as f: origen=list(csv.DictReader(f))
        with (CARPETA/f'mediciones_calibradas_{escenario}.csv').open(newline='',encoding='utf-8') as f: salida=list(csv.DictReader(f))
        assert len(origen)==len(salida)==4321
        for o, s in zip(origen,salida):
            assert all(s[k]==v for k,v in o.items())
            for j, canal in enumerate(('rtd','ntc')):
                assert math.isclose(float(s[f'{canal}_calibrada_C']),np.polyval(coef[j],float(o[f'{canal}_temperatura_C'])),abs_tol=1e-12)
    print('Baños, referencia común, aislamiento de validación y reconstrucción: aprobados')
    print('Puerta cerrada ≥ 10 min, Jacobiano, covarianza y 100 realizaciones reproducibles: aprobados')
    print('Sigmas analíticas:', sigma, 'Monte Carlo:', std)


if __name__ == '__main__': main()
