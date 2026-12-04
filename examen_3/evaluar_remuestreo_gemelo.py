"""Campana gemelo: baseline y variantes preseleccionadas sin acceso a verdad."""
import csv,json,os,time
from pathlib import Path
import numpy as np
from campana import ROOT,leer,estable
from estimadores import H,Q,R,P0,discretizar
from estudio_remuestreo import construir
from evaluar_optimizacion import matriz
P=ROOT/'resultados'/'remuestreo_avanzado'

def nis_vector(datos,r):
 out=np.full(len(r),np.nan)
 for k in range(len(r)):
  ok=np.isfinite(r[k,11:14])
  if not ok.any():continue
  if not k:pred=P0
  else:
   m=datos[k-1];F,_=discretizar(int(m['puerta_conocida']) if m['puerta_conocida'] else 0);pred=F@matriz(r[k-1])@F.T+Q
  h=H[ok];S=h@pred@h.T+R[np.ix_(ok,ok)];inn=r[k,11:14][ok];out[k]=inn@np.linalg.solve(S,inn)
 return out

def main():
 seed=int(os.environ['SEMILLA_REM_GEMELO']);phase=os.environ.get('FASE_REM_GEMELO','desarrollo');base=Path(os.environ.get('DATOS_REM_GEMELO',str(ROOT/'datos')))
 cand=json.loads((P/('preseleccion.json' if phase=='desarrollo' else 'congelacion.json')).read_text(encoding='utf-8'))
 selected=cand['preseleccion'] if phase=='desarrollo' else ([cand['pf_candidato']] if cand.get('pf_candidato') else [])
 configs=[dict(metodo='sistematico',umbral=.5)]+selected
 configs=[dict(metodo=z['metodo'],umbral=float(z['umbral'])) for z in configs];rows=[]
 for case in ('nominal','puerta_oculta','perdida','falla'):
  data=leer(base/f'{case}_{seed}_mediciones.csv');assert not any(x in data[0] for x in ('T_producto_C','puerta_real'))
  results={}
  for cfg in configs:
   for n in (200,1000):
    diag=[];clock={'kf_ns':0,'pf_ns':0};t0=time.perf_counter();r=construir(cfg['metodo'],cfg['umbral'])(data,n,980000+seed,tiempos=clock,diagnosticos=diag);elapsed=time.perf_counter()-t0
    if not np.isfinite(r[:,[3,8,15,17,18,19,20,21]]).all():raise FloatingPointError('Salida no finita')
    assert np.max(np.abs(r[:,20]-1))<1e-10 and np.array_equal(r[:,21].astype(bool),(r[:,1]>0)&(r[:,19]<n*cfg['umbral']))
    results[(cfg['metodo'],cfg['umbral'],n)]=(r,diag,clock,elapsed)
  v=leer(base/f'{case}_{seed}_verdad.csv');tp=np.array([float(x['T_producto_C']) for x in v]);t=np.arange(len(tp))*10
  events=json.loads((base/f'{case}_{seed}_parametros_verdad.json').read_text(encoding='utf-8'))['eventos_puerta'];stable=estable(t,events)
  r=results[('sistematico',.5,200)][0];ns=nis_vector(data,r)
  for cfg in configs:
   for n in (200,1000):
    r,diag,clock,elapsed=results[(cfg['metodo'],cfg['umbral'],n)];var=np.array([x['var_tp'] for x in diag]);anc=np.array([x['ancestros_despues'] for x in diag]);sd=np.sqrt(r[:,8]);methods=[]
    if cfg==configs[0] and n==200:methods.append(('KF',r[:,3],r[:,3]-1.96*sd,r[:,3]+1.96*sd))
    methods.append((f'PF{n}',r[:,15],r[:,17],r[:,18]))
    for meth,y,lo,hi in methods:
     for segment,mask in [('global',np.ones(len(t),bool)),('estable',stable),('perturbada',~stable)]:
      er=y[mask]-tp[mask];w=hi[mask]-lo[mask];inn=r[:,11];pairs=mask[:-1]&mask[1:]&np.isfinite(inn[:-1])&np.isfinite(inn[1:])
      rows.append(dict(seed=seed,fase=phase,escenario=case,metodo=meth,remuestreo='baseline' if meth=='KF' else cfg['metodo'],umbral='' if meth=='KF' else cfg['umbral'],segmento=segment,rmse=float(np.sqrt(np.mean(er**2))),sesgo=float(er.mean()),cobertura=float(np.mean((lo[mask]<=tp[mask])&(tp[mask]<=hi[mask]))),ancho=float(w.mean()),ancho_max=float(w.max()),varianza=float(np.mean(r[mask,8] if meth=='KF' else var[mask])),nis=float(np.nanmean(ns[mask])) if meth=='KF' else '',innov_lag1=float(np.corrcoef(inn[:-1][pairs],inn[1:][pairs])[0,1]) if meth=='KF' else '',neff='' if meth=='KF' else float(r[mask,19].mean()),frecuencia='' if meth=='KF' else float(r[mask,21].mean()),ancestros='' if meth=='KF' else float(anc[mask].mean()),ancestros_final='' if meth=='KF' else int(anc[-1]),tiempo_us=(clock['kf_ns'] if meth=='KF' else clock['pf_ns'])/len(r)/1000,fallas=0))
  print(phase,seed,case,'terminado',flush=True)
  with (P/f'{phase}_gemelo_{seed}.csv').open('w',newline='',encoding='utf-8') as f:
   w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
