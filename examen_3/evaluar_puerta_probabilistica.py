"""Ensayo de puerta probabilistica causal solo sobre desarrollo."""
import csv,json,os,time
from pathlib import Path
import numpy as np
from campana import ROOT,leer,estable
from estimadores import filtrar,H,Q,R,P0,PROB_PUERTA,discretizar
from evaluar_optimizacion import matriz
from puerta_probabilistica_experimental import clasificar,filtrar_mixto,mixto
P=ROOT/'resultados'/'remuestreo_avanzado'

def nis_serie(datos,r,soft):
 out=np.full(len(r),np.nan)
 for k in range(len(r)):
  valid=np.isfinite(r[k,11:14])
  if not valid.any():continue
  if k==0:pred=P0
  else:
   prev=datos[k-1];p=float(prev['puerta_conocida']) if prev['puerta_conocida']!='' else 0.
   F,_=mixto(p) if soft else discretizar(int(p));pred=F@matriz(r[k-1])@F.T+Q
  h=H[valid];S=h@pred@h.T+R[np.ix_(valid,valid)];inn=r[k,11:14][valid];out[k]=inn@np.linalg.solve(S,inn)
 return out

def main():
 seed=int(os.environ['SEMILLA_PUERTA']);phase=os.environ.get('FASE_PUERTA','desarrollo');base=Path(os.environ.get('DATOS_PUERTA',str(ROOT/'datos')));rows=[]
 for case in ('nominal','puerta_oculta','perdida','falla'):
  data=leer(base/f'{case}_{seed}_mediciones.csv');start=time.perf_counter();m,p=clasificar(data);class_s=time.perf_counter()-start
  res={}
  for mode in ('original','probabilistico'):
   t=time.perf_counter();result=(filtrar(data,2,971000+seed) if mode=='original' else filtrar_mixto()(m,2,971000+seed));seconds=time.perf_counter()-t
   res[mode]=(result,seconds+(class_s if mode=='probabilistico' else 0))
  v=leer(base/f'{case}_{seed}_verdad.csv');truth=np.array([float(z['T_producto_C']) for z in v]);door=np.array([int(z['puerta_real']) for z in v]);t=np.arange(len(v))*10
  events=json.loads((base/f'{case}_{seed}_parametros_verdad.json').read_text(encoding='utf-8'))['eventos_puerta'];stable=estable(t,events)
  for mode in ('original','probabilistico'):
   r,elapsed=res[mode];ns=nis_serie(data if mode=='original' else m,r,mode!='original');sig=np.sqrt(r[:,8]);lo=r[:,3]-1.96*sig;hi=r[:,3]+1.96*sig
   for label,mask in [('global',np.ones(len(v),bool)),('estable',stable)]:
    err=r[mask,3]-truth[mask];inn=r[:,11];ok=mask[1:]&mask[:-1]&np.isfinite(inn[1:])&np.isfinite(inn[:-1]);lag=float(np.corrcoef(inn[:-1][ok],inn[1:][ok])[0,1])
    rows.append(dict(seed=seed,escenario=case,modo=mode,segmento=label,rmse=float(np.sqrt(np.mean(err**2))),sesgo=float(err.mean()),cobertura=float(np.mean((lo[mask]<=truth[mask])&(truth[mask]<=hi[mask]))),ancho=float(np.mean(hi[mask]-lo[mask])),ancho_max=float(np.max(hi[mask]-lo[mask])),nis=float(np.nanmean(ns[mask])),innov_lag1=lag,brier=float(np.mean((p[mask]-door[mask])**2)) if mode=='probabilistico' else '',brier_climatologia=float(np.mean((PROB_PUERTA-door[mask])**2)) if mode=='probabilistico' else '',costo_us=elapsed/len(v)*1e6))
  print(seed,case,'completado',flush=True)
 with (P/f'puerta_prob_{phase}_{seed}.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
