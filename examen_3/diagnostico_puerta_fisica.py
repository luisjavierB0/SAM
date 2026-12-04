"""Puerta oculta vs observada, solo diagnostico en desarrollo 501-505."""
import csv,json,time
from pathlib import Path
import numpy as np
from campana import ROOT,leer,estable
from estimadores import filtrar

OUT=ROOT/'resultados'/'puerta_fisica';OUT.mkdir(exist_ok=True)

def metrics(r,tp,mask,n,seed,mode,timing):
    sd=np.sqrt(r[:,8]); entries=[('KF',r[:,3],r[:,3]-1.96*sd,r[:,3]+1.96*sd)] if n==200 else []
    entries.append((f'PF{n}',r[:,15],r[:,17],r[:,18]))
    result=[]
    for method,y,lo,hi in entries:
      for label,sel in [('total',np.ones(len(tp),bool)),('estable',mask)]:
        error=y[sel]-tp[sel]
        result.append(dict(seed=seed,modo=mode,metodo=method,segmento=label,rmse=float(np.sqrt(np.mean(error**2))),sesgo=float(error.mean()),cobertura=float(np.mean((lo[sel]<=tp[sel])&(tp[sel]<=hi[sel]))),ancho=float(np.mean(hi[sel]-lo[sel])),varianza=float(np.mean(r[sel,8])) if method=='KF' else None,neff=None if method=='KF' else float(np.mean(r[sel,19])),remuestreos=None if method=='KF' else int(np.sum(r[sel,21])),tiempo_us=timing['kf_ns' if method=='KF' else 'pf_ns']/len(tp)/1000))
    return result

def main():
 rows=[]
 for seed in range(501,506):
  m=leer(ROOT/f'datos/puerta_oculta_{seed}_mediciones.csv')
  v=leer(ROOT/f'datos/puerta_oculta_{seed}_verdad.csv')
  tp=np.array([float(x['T_producto_C']) for x in v]);t=np.arange(len(tp))*10
  events=json.loads((ROOT/f'datos/puerta_oculta_{seed}_parametros_verdad.json').read_text(encoding='utf-8'))['eventos_puerta'];mask=estable(t,events)
  for mode in ('oculta','oraculo'):
   datos=[dict(x,puerta_conocida=(v[k]['puerta_real'] if mode=='oraculo' else '')) for k,x in enumerate(m)]
   for n in (200,1000):
    timer={'kf_ns':0,'pf_ns':0};r=filtrar(datos,n,900000+seed,tiempos=timer)
    rows+=metrics(r,tp,mask,n,seed,mode,timer)
    np.savez_compressed(OUT/f'{seed}_{mode}_{n}.npz',r=r)
    print(seed,mode,n,flush=True)
  with (OUT/'potencial.csv').open('w',newline='',encoding='utf-8') as f:
   w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
