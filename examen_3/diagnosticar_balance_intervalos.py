"""Diagnostico de error y anchos usando trayectorias de desarrollo."""
import csv
from pathlib import Path
import numpy as np
from scipy.special import ndtr
from intervalos_predictivos import ajuste
P=Path(__file__).resolve().parent/'resultados'/'balance_intervalos'

def quantil_signed(groups,prob):
 a=[np.sort(x) for x in groups];lo=min(x[0] for x in a);hi=max(x[-1] for x in a)
 for _ in range(60):
  mid=(lo+hi)/2;cdf=np.mean([np.searchsorted(x,mid,side='right')/len(x) for x in a])
  if cdf>=prob:hi=mid
  else:lo=mid
 return float(hi)

def ancho_normal(mu,sigma,prob):
 if sigma==0:return 2*abs(mu)
 lo=0.;hi=2*(abs(mu)+10*sigma)
 for _ in range(60):
  w=(lo+hi)/2;cov=ndtr((w/2-mu)/sigma)-ndtr((-w/2-mu)/sigma)
  if cov>=prob:hi=w
  else:lo=w
 return float(hi)

def main():
 rows=[]
 for case in ('nominal','puerta_oculta','perdida','falla'):
  for mode in ('baseline','fisico'):
   for j,name in enumerate(('KF','PF200','PF1000')):
    for segment in ('global','estable'):
     groups=[];cor=[]
     for seed in range(501,506):
      with np.load(P/f'filtrado_desarrollo_{seed}_{case}.npz') as d:
       e=d[mode][j,0]-d['tp'];mask=np.ones(len(e),bool) if segment=='global' else d['estable'].astype(bool)
       groups.append(e[mask]);pairs=mask[:-1]&mask[1:]
       cor.append(float(np.corrcoef(e[:-1][pairs],e[1:][pairs])[0,1]))
     mu=float(np.mean([x.mean() for x in groups]));var=float(np.mean([np.mean(x*x) for x in groups])-mu*mu);sigma=np.sqrt(max(0,var));ab=[np.abs(x) for x in groups]
     row=dict(escenario=case,modo=mode,metodo=name,segmento=segment,trayectorias=5,sesgo=mu,dispersion=float(sigma),q05=quantil_signed(groups,.05),q95=quantil_signed(groups,.95),autocorr_lag1=float(np.mean(cor)))
     for p in (.85,.9,.95):
      tag=str(int(p*100));row['ancho_empirico_'+tag]=2*ajuste(ab,p);row['ancho_gauss_'+tag]=ancho_normal(mu,sigma,p)
     rows.append(row)
 with (P/'diagnostico_desarrollo.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 print('Diagnostico desarrollo:',len(rows),'grupos')
if __name__=='__main__':main()
