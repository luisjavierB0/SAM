"""Comprueba el diagnóstico A/B y su separación entre observables y verdad."""
import csv
import numpy as np
from comparacion_ab import SALIDA,ROOT,CAMPOS,adaptar,mascara_estable
from estimadores import filtrar
from campana import leer


def main():
    for seed in range(101,106):
        for caso in ('nominal','puerta_oculta'):
            for fuente,ruta in [('oficial',SALIDA/'datos_oficiales'),('propio',ROOT/'datos')]:
                datos=leer(ruta/f'{caso}_{seed}_mediciones.csv')
                observable=adaptar(datos,caso)
                assert len(observable)==4321 and all(tuple(x.keys())==CAMPOS for x in observable)
                assert all((x['puerta_conocida']!='')==(caso=='nominal') for x in observable)
                if fuente=='oficial':
                    alterados=[dict(x,T_producto_C='9999',puerta_real='1',T_aire_C='-999') for x in datos[:100]]
                    limpio=adaptar(alterados,caso)
                    assert limpio==observable[:100]
                    assert np.array_equal(filtrar(limpio,200,123),filtrar(observable[:100],200,123),equal_nan=True)
                salida=SALIDA/f'oficial_{caso}_{seed}_estimaciones.npz' if fuente=='oficial' else ROOT/f'resultados/cierre/{caso}_{seed}_estimaciones.npz'
                with np.load(salida) as estimaciones:
                    for n in (200,1000):
                        reproducida=filtrar(observable[:80],n=n,semilla=900000+seed)
                        assert np.array_equal(reproducida,estimaciones[f'pf{n}'][:80],equal_nan=True)
                verdad=leer(ruta/f'{caso}_{seed}_verdad.csv')
                assert len(verdad)==4321 and all(float(x['t_s'])==10*i for i,x in enumerate(verdad))
                d=np.array([int(float(x['puerta_real'])) for x in verdad]);esperada=[];racha=0
                for valor in d:
                    racha=racha+1 if valor==0 else 0
                    esperada.append(racha>=61)
                assert np.array_equal(mascara_estable(verdad),np.array(esperada))
    with (SALIDA/'detalle_por_trayectoria.csv').open(encoding='utf-8',newline='') as f:detalles=list(csv.DictReader(f))
    with (SALIDA/'tabla_ab.csv').open(encoding='utf-8',newline='') as f:tabla=list(csv.DictReader(f))
    assert len(detalles)==120 and len(tabla)==24
    for r in tabla:
        filas=[x for x in detalles if all(x[k]==r[k] for k in ('escenario','metodo','segmento','fuente'))]
        assert len(filas)==5 and len({x['semilla'] for x in filas})==5
        for clave in ('rmse_C','sesgo_C','ancho95_C','cobertura95'):
            assert abs(np.mean([float(x[clave]) for x in filas])-float(r[clave+'_media']))<1e-12
    print('A/B: columnas observables, puerta oculta, aislamiento de verdad y 10 escenarios verificados')
    print('Reproducción de ambos PF, estabilidad conservadora, 120 registros y 24 agregados: aprobados')


if __name__=='__main__':main()
