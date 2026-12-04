"""Comprueba causalidad, ausencia de verdad y perdida total de mediciones."""
import numpy as np
from campana import ROOT,leer
from detector_puerta_fisica import detectar

def main():
    m=leer(ROOT/'datos/perdida_501_mediciones.csv');a,trace=detectar(m)
    for k in (0,1,100,700,2160,2190,2219,2220):
        pref,t=detectar(m[:k+1]);assert np.array_equal(t,trace[:k+1],equal_nan=True)
    alteradas=[dict(r,puerta_real='1',T_producto_C='9999',parametro_verdadero='0') for r in m]
    _,t=detectar(alteradas);assert np.array_equal(t,trace,equal_nan=True)
    assert np.all(trace[2160:2220,0]==0) and all(x['puerta_conocida'] in ('0','1') for x in a)
    nominal=leer(ROOT/'datos/nominal_501_mediciones.csv');b,_=detectar(nominal)
    assert all(x['puerta_conocida']==y['puerta_conocida'] for x,y in zip(nominal,b))
    print('Prefijos causales, aislamiento de verdad, perdida y puerta conocida: aprobados')
if __name__=='__main__':main()
