"""Verificaciones de causalidad y extremos de la clasificacion experimental."""
import numpy as np
import estimadores as e
from campana import ROOT,leer
from puerta_probabilistica_experimental import clasificar,filtrar_mixto,mixto

def main():
 for d in (0,1):
  a,b=mixto(d);c,f=e.discretizar(d);assert np.array_equal(a,c) and np.array_equal(b,f)
 m=leer(ROOT/'datos/perdida_501_mediciones.csv');rows,p=clasificar(m)
 assert np.all(np.isfinite(p)) and np.all((p>=0)&(p<=1))
 for k in (0,1,100,2160,2190,2219,2220):
  _,q=clasificar(m[:k+1]);assert np.allclose(q,p[:k+1])
 altered=[dict(x,puerta_real='1',T_producto_C='9999') for x in m];_,q=clasificar(altered);assert np.array_equal(p,q)
 assert not np.all(p[2160:2220]==0) # sin observaciones se propaga la probabilidad previa
 known=leer(ROOT/'datos/nominal_501_mediciones.csv')[:100];data,_=clasificar(known)
 a=e.filtrar(known,200,19);b=filtrar_mixto()(data,200,19)
 assert np.allclose(a,b,equal_nan=True,atol=1e-12)
 print('Extremos fisicos, prefijos causales, aislamiento de verdad y perdida: aprobados')
if __name__=='__main__':main()
