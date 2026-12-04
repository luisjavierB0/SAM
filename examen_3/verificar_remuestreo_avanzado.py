"""Verifica remuestreo, casos extremos y estadisticas antes de seleccionar."""
import numpy as np
from consistencia import crear
from estudio_remuestreo import remuestreo,construir

def main():
 p=np.array([.01,.09,.15,.30,.45]);n=len(p)
 for method in ('sistematico','estratificado','residual','residual_estratificado'):
  rng=np.random.default_rng(228);counts=np.zeros(n)
  for _ in range(12000):
   ix=remuestreo(p,rng,method);assert len(ix)==n and np.all((ix>=0)&(ix<n));counts+=np.bincount(ix,minlength=n)
  assert np.max(np.abs(counts/12000-n*p))<.03
  assert np.all(remuestreo(np.array([0.,0.,1.,0.]),rng,method)==2)
  assert len(np.unique(remuestreo(np.full(5,.2),rng,method)))==5
  data,_=crear(3101,100)
  for k in range(25,35):
   for c in ('T_RTD_C','T_NTC_C','T_pared_C'):data[k][c]=''
  d=[];r=construir(method,.5)(data,200,9123,diagnosticos=d)
  assert np.all(r[25:35,1]==0) and np.all(r[25:35,21]==0)
  assert np.array_equal(r[:,21].astype(bool),(r[:,1]>0)&(r[:,19]<100))
  assert np.max(np.abs(r[:,20]-1))<1e-12 and all(x['var_tp']>=0 for x in d)
  # En la primera observacion ningun remuestreo ha modificado aun los cuantiles.
  baseline=construir('sistematico',.5)(data[:1],200,9123)
  assert np.array_equal(r[0,14:21],baseline[0,14:21])
  print(method,'esperanza de descendientes, casos extremos y pesos previos: aprobados')
if __name__=='__main__':main()
