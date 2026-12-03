"""Compara cuantiles previos y corregidos en desarrollo 101, sin modificar estimaciones previas."""
import json
import numpy as np
from campana import ROOT,OUT,leer
from estimadores import filtrar


def main():
    resultados={}
    for escenario in ('nominal','puerta_oculta'):
        m=leer(ROOT/f'datos/{escenario}_101_mediciones.csv')
        nuevos={n:filtrar(m,n,900101) for n in (200,1000)}
        with np.load(OUT/f'{escenario}_101_estimaciones.npz') as f:
            anteriores={n:f[f'pf{n}'].copy() for n in (200,1000)}
        v=leer(ROOT/f'datos/{escenario}_101_verdad.csv');tp=np.array([float(x['T_producto_C']) for x in v])
        resultados[escenario]={}
        for n in (200,1000):
            a,b=anteriores[n],nuevos[n]
            assert np.array_equal(a[:,:17],b[:,:17],equal_nan=True)
            def medidas(z):
                return {'cobertura':float(((z[:,17]<=tp)&(tp<=z[:,18])).mean()),'ancho_C':float(np.mean(z[:,18]-z[:,17]))}
            resultados[escenario][str(n)]={'antes':medidas(a),'despues':medidas(b),
                'max_cambio_extremos_C':float(np.max(np.abs(a[:,17:19]-b[:,17:19])))}
    p=ROOT/'resultados'/'cierre';p.mkdir(exist_ok=True)
    (p/'comparacion_percentiles.json').write_text(json.dumps(resultados,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(resultados,indent=2,ensure_ascii=False))


if __name__=='__main__':main()
