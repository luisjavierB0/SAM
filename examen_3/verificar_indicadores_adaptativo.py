"""Pruebas de causalidad, ausencia de fuga y ausencia de recorte."""
import numpy as np
from consistencia import crear
from estimadores import filtrar,H,P0,R
from calibracion_adaptativa import indicadores,amplitud,ampliar

def main():
 m,_=crear(550001,160)
 for k in range(25,35):
  for col in ('T_RTD_C','T_NTC_C','T_pared_C'):m[k][col]=''
 for row in m:row['puerta_conocida']=''
 a=filtrar(m,200,101);b=filtrar(m,1000,101);f=indicadores(m,a,b)
 assert np.all(np.isfinite(f)) and np.all(f[:,0:3]>=0)
 for k in (0,24,25,30,34,35,100):
  pref=indicadores(m[:k+1],a[:k+1],b[:k+1]);assert np.allclose(pref,f[:k+1])
 altered=[dict(z,puerta_real='1',T_producto_C='9999',escenario='falla') for z in m]
 assert np.array_equal(f,indicadores(altered,a,b))
 assert np.allclose(f[25:35,0],f[24,0]) and np.allclose(f[25:35,1],f[24,1])
 assert np.isclose(f[25,2],1/6) and np.isclose(f[34,2],10/6) and f[35,2]==0
 S=H@P0@H.T+R;e=a[0,11:14];nis=float(e@np.linalg.solve(S,e)/3);assert np.isclose(f[0,1],59/60+nis/60)
 c={'indice_indicador':0,'umbral_desarrollo':.1,'metodos':{'KF':{'fijo':.2,'niveles':{'bajo':.1,'alto':.3},'normalizado':.4}}}
 features=np.zeros((2,5));features[1,0]=1.;q=amplitud(features,'KF',c,'normalizado');lo,hi=ampliar(np.array([0.,0.]),np.array([.5,.5]),q)
 assert hi[1]-lo[1]>2 and q[1]>q[0] # no se recorta al limite del examen
 print('Prefijos causales, NIS, ausencia de verdad/etiqueta, datos ausentes y no recorte: aprobados')
if __name__=='__main__':main()
