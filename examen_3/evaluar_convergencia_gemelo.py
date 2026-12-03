"""Comparacion emparejada baseline/candidato en el gemelo E2, sin puerta verdadera."""
import csv,json,os,time
from pathlib import Path
import numpy as np
from campana import ROOT,leer,estable
from estimadores import filtrar
from convergencia_pf import ordenado
from evaluar_optimizacion import nis_innov,comprobar
OUT=ROOT/'resultados'/'convergencia_pf';OUT.mkdir(exist_ok=True)
DATA=Path(os.environ.get('DATOS_GEMELO',str(ROOT/'datos')))

def main():
 seed=int(os.environ['SEMILLA_GEMELO']);phase=os.environ.get('FASE_GEMELO','desarrollo');modes=os.environ.get('MODOS_PF','original,orden_tp').split(',');rows=[]
 for case in ('nominal','puerta_oculta','perdida','falla'):
  data=leer(DATA/f'{case}_{seed}_mediciones.csv')
  assert len(data)==4321 and not any(k in data[0] for k in ('T_producto_C','puerta_real'))
  results={}
  for mode in modes:
   fun=filtrar if mode=='original' else ordenado
   for n in (200,1000):
    diag=[];clock={'kf_ns':0,'pf_ns':0};start=time.perf_counter();r=fun(data,n,940000+seed,tiempos=clock,diagnosticos=diag);elapsed=time.perf_counter()-start
    comprobar(r,n);results[(mode,n)]=(r,diag,clock,elapsed)
  truth=leer(DATA/f'{case}_{seed}_verdad.csv');tp=np.array([float(z['T_producto_C']) for z in truth]);t=np.arange(len(tp))*10
  events=json.loads((DATA/f'{case}_{seed}_parametros_verdad.json').read_text(encoding='utf-8'))['eventos_puerta'];stable=estable(t,events)
  r=results[(modes[0],200)][0];nis,imu,lag=nis_innov(data,r,'original')
  for mode in modes:
   for n in (200,1000):
    r,diag,clock,elapsed=results[(mode,n)];var=np.array([x['var_tp'] for x in diag]);anc=np.array([x['ancestros_despues'] for x in diag]);s=np.sqrt(r[:,8]);methods=[('KF',r[:,3],r[:,3]-1.96*s,r[:,3]+1.96*s)] if n==200 and mode==modes[0] else []
    methods.append((f'PF{n}',r[:,15],r[:,17],r[:,18]))
    for method,y,lo,hi in methods:
     for seg,mask in [('global',np.ones(len(t),bool)),('estable',stable)]:
      err=y[mask]-tp[mask];width=hi[mask]-lo[mask]
      rows.append(dict(semilla=seed,fase=phase,escenario=case,metodo=method,modo='baseline' if method=='KF' else mode,segmento=seg,rmse=float(np.sqrt(np.mean(err**2))),sesgo=float(err.mean()),cobertura=float(np.mean((lo[mask]<=tp[mask])&(tp[mask]<=hi[mask]))),ancho=float(width.mean()),ancho_max=float(width.max()),varianza=float(np.mean(r[mask,8] if method=='KF' else var[mask])),nis=nis if method=='KF' else '',innov_rtd=imu[0] if method=='KF' else '',innov_lag1=lag[0] if method=='KF' else '',neff='' if method=='KF' else float(r[mask,19].mean()),remuestreo='' if method=='KF' else float(r[mask,21].mean()),ancestros='' if method=='KF' else float(anc[mask].mean()),tiempo_us=(clock['kf_ns'] if method=='KF' else clock['pf_ns'])/len(r)/1000,fallas=0))
  print(phase,seed,case,'completado',flush=True)
  with (OUT/f'{phase}_gemelo_{seed}.csv').open('w',newline='',encoding='utf-8') as f:
   w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
