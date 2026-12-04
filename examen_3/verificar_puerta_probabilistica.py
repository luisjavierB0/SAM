"""Verificaciones de causalidad y extremos de la clasificacion experimental."""
import numpy as np
import estimadores as e
from consistencia import crear
from puerta_probabilistica_experimental import clasificar,filtrar_mixto,mixto
from evaluar_optimizacion import matriz

def main():
 for d in (0,1):
  a,b=mixto(d);c,f=e.discretizar(d);assert np.array_equal(a,c) and np.array_equal(b,f)
 m,_=crear(501,2221)
 for k,row in enumerate(m):
  row['puerta_conocida']=''
  if 2160<=k<2220:
   for name in ('T_RTD_C','T_NTC_C','T_pared_C'):row[name]=''
 rows,p=clasificar(m)
 assert np.all(np.isfinite(p)) and np.all((p>=0)&(p<=1))
 for k in (0,1,100,2160,2190,2219,2220):
  _,q=clasificar(m[:k+1]);assert np.allclose(q,p[:k+1])
 altered=[dict(x,puerta_real='1',T_producto_C='9999') for x in m];_,q=clasificar(altered);assert np.array_equal(p,q)
 assert not np.all(p[2160:2220]==0) # sin observaciones se propaga la probabilidad previa
 salida=filtrar_mixto()(rows[:2221],200,19)
 for k in range(2160,2220):
  prev=rows[k-1];F,B=mixto(float(prev['puerta_conocida']));u=np.array([float(prev['q_frio_W']),float(prev['T_amb_C'])])
  assert np.allclose(salida[k,2:5],F@salida[k-1,2:5]+B@u,atol=1e-10)
  assert np.allclose(matriz(salida[k]),F@matriz(salida[k-1])@F.T+e.Q,atol=1e-10)
  previo_neff=200. if salida[k-1,21] else salida[k-1,19]
  assert salida[k,21]==0 and np.isclose(salida[k,19],previo_neff)
 known,_=crear(501,100);data,_=clasificar(known)
 a=e.filtrar(known,200,19);b=filtrar_mixto()(data,200,19)
 assert np.allclose(a,b,equal_nan=True,atol=1e-12)
 print('Extremos fisicos, prefijos causales, aislamiento de verdad y perdida: aprobados')
if __name__=='__main__':main()
