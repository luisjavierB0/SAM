"""Mismo modo probabilistico para PF bootstrap; solo evaluacion experimental."""
import csv,json,os,time
from pathlib import Path
import numpy as np
from campana import ROOT,leer,estable
from puerta_probabilistica_experimental import clasificar,filtrar_mixto
P=ROOT/'resultados'/'remuestreo_avanzado'

def main():
 seed=int(os.environ['SEMILLA_PUERTA_PF']);phase=os.environ.get('FASE_PUERTA_PF','desarrollo');base=Path(os.environ.get('DATOS_PUERTA_PF',str(ROOT/'datos')));rows=[]
 for case in ('nominal','puerta_oculta','perdida','falla'):
  data=leer(base/f'{case}_{seed}_mediciones.csv');start=time.perf_counter();m,p=clasificar(data);cost_detector=time.perf_counter()-start
  results={}
  for n in (200,1000):
   diag=[];clock={'kf_ns':0,'pf_ns':0};r=filtrar_mixto()(m,n,980000+seed,tiempos=clock,diagnosticos=diag)
   assert np.isfinite(r[:,[3,8,15,17,18,19,20,21]]).all() and np.max(np.abs(r[:,20]-1))<1e-10
   results[n]=(r,diag,clock)
  truth=leer(base/f'{case}_{seed}_verdad.csv');tp=np.array([float(z['T_producto_C']) for z in truth]);door=np.array([int(z['puerta_real']) for z in truth]);t=np.arange(len(tp))*10
  events=json.loads((base/f'{case}_{seed}_parametros_verdad.json').read_text(encoding='utf-8'))['eventos_puerta'];stable=estable(t,events)
  for n in (200,1000):
   r,diag,clock=results[n];var=np.array([z['var_tp'] for z in diag]);anc=np.array([z['ancestros_despues'] for z in diag]);y=r[:,15];lo=r[:,17];hi=r[:,18]
   for seg,mask in [('global',np.ones(len(t),bool)),('estable',stable),('perturbada',~stable)]:
    err=y[mask]-tp[mask];w=hi[mask]-lo[mask]
    rows.append(dict(seed=seed,fase=phase,escenario=case,metodo=f'PF{n}',segmento=seg,rmse=float(np.sqrt(np.mean(err*err))),sesgo=float(err.mean()),cobertura=float(np.mean((lo[mask]<=tp[mask])&(tp[mask]<=hi[mask]))),ancho=float(w.mean()),ancho_max=float(w.max()),varianza=float(var[mask].mean()),neff=float(r[mask,19].mean()),frecuencia=float(r[mask,21].mean()),ancestros=float(anc[mask].mean()),ancestros_final=int(anc[-1]),costo_us=(clock['pf_ns']/1e9+cost_detector)/len(t)*1e6,brier=float(np.mean((p[mask]-door[mask])**2)),fallas=0))
  print(phase,seed,case,'terminado',flush=True)
  with (P/f'puerta_prob_pf_{phase}_{seed}.csv').open('w',newline='',encoding='utf-8') as f:
   w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
