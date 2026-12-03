"""Auditoría de la prueba de estrés y de la clasificación de alarmas."""
import json
import numpy as np
from campana import leer,alarmas
from pathlib import Path

D=Path(__file__).resolve().parent/'resultados'/'cierre'/'estres'


def main():
    m=leer(D/'mediciones.csv');v=leer(D/'verdad.csv')
    assert len(m)==len(v)==4321 and all(float(x['q_frio_W'])==0 for x in m[:-1])
    assert all(x['puerta_conocida']=='' for x in m)
    assert not any(k in m[0] for k in ('Tp_C','puerta_real','Ta_C'))
    t=np.array([float(x['t_s']) for x in v]);tp=np.array([float(x['Tp_C']) for x in v])
    assert np.any(tp> -15)
    resumen=json.loads((D/'resumen.json').read_text(encoding='utf-8'))
    assert resumen['inicio_excursion_s']==int(t[np.flatnonzero(tp> -15)[0]])
    with np.load(D/'estimaciones.npz') as datos:
        r=datos['pf200'];r2=datos['pf1000'];s=np.sqrt(r[:,8])
        metodos={'KF':(r[:,3]-1.96*s,r[:,3]+1.96*s),'PF200':(r[:,17],r[:,18]),'PF1000':(r2[:,17],r2[:,18])}
        for nombre,(lo,hi) in metodos.items():
            a=alarmas(tp,lo,hi);esperado=resumen['metodos'][nombre]
            assert all(a[k]==esperado[k] for k in a)
            assert np.all(lo<=hi) and np.isfinite(lo).all() and np.isfinite(hi).all()
            print(nombre,'falsas=',a['falsas_alarmas_muestras'],'omisiones=',a['omisiones_muestras'],
                  'indeterminadas=',a['indeterminadas_muestras'],'demoras_s=',a['demoras_s'])
    print('Estrés NO oficial: separación de verdad, excursión y alarmas comprobadas')


if __name__=='__main__':main()
