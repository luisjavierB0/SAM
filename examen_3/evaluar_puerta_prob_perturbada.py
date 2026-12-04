"""Calcula segmento perturbado de KF con configuracion congelada."""
import csv,json,os,time
from pathlib import Path
import numpy as np
from campana import ROOT,leer,estable
from estimadores import filtrar,PROB_PUERTA
from puerta_probabilistica_experimental import clasificar,filtrar_mixto
from evaluar_puerta_probabilistica import nis_serie
P=ROOT/'resultados'/'remuestreo_avanzado'
def main():
 seed=int(os.environ['SEMILLA_EXTRA']);base=Path(os.environ['DATOS_EXTRA']);rows=[]
 for case in ('nominal','puerta_oculta','perdida','falla'):
  data=leer(base/f'{case}_{seed}_mediciones.csv');t0=time.perf_counter();m,p=clasificar(data);class_s=time.perf_counter()-t0;res={}
  for mode in ('original','probabilistico'):
   t0=time.perf_counter();r=filtrar(data,2,971000+seed) if mode=='original' else filtrar_mixto()(m,2,971000+seed);elapsed=time.perf_counter()-t0+(class_s if mode=='probabilistico' else 0);res[mode]=(r,elapsed)
  v=leer(base/f'{case}_{seed}_verdad.csv');tp=np.array([float(z['T_producto_C']) for z in v]);door=np.array([int(z['puerta_real']) for z in v]);t=np.arange(len(v))*10;events=json.loads((base/f'{case}_{seed}_parametros_verdad.json').read_text(encoding='utf-8'))['eventos_puerta'];mask=~estable(t,events)
  for mode in ('original','probabilistico'):
   r,elapsed=res[mode];ns=nis_serie(data if mode=='original' else m,r,mode!='original');sig=np.sqrt(r[:,8]);lo=r[:,3]-1.96*sig;hi=r[:,3]+1.96*sig;err=r[mask,3]-tp[mask];inn=r[:,11];ok=mask[1:]&mask[:-1]&np.isfinite(inn[1:])&np.isfinite(inn[:-1])
   rows.append(dict(seed=seed,escenario=case,modo=mode,segmento='perturbada',rmse=float(np.sqrt(np.mean(err**2))),sesgo=float(err.mean()),cobertura=float(np.mean((lo[mask]<=tp[mask])&(tp[mask]<=hi[mask]))),ancho=float(np.mean(hi[mask]-lo[mask])),ancho_max=float(np.max(hi[mask]-lo[mask])),nis=float(np.nanmean(ns[mask])),innov_lag1=float(np.corrcoef(inn[:-1][ok],inn[1:][ok])[0,1]),brier=float(np.mean((p[mask]-door[mask])**2)) if mode=='probabilistico' else '',brier_climatologia=float(np.mean((PROB_PUERTA-door[mask])**2)) if mode=='probabilistico' else '',costo_us=elapsed/len(v)*1e6))
 with (P/f'puerta_prob_perturbada_independiente_{seed}.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 print(seed,'segmentos perturbados registrados',flush=True)
if __name__=='__main__':main()
