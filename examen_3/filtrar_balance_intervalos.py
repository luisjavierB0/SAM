"""Calcula posteriores con solo observables; conserva verdad solo para evaluacion offline."""
import csv,json,os,time,hashlib
from pathlib import Path
import numpy as np
from campana import ROOT,leer,estable
from estimadores import filtrar
from puerta_probabilistica_experimental import clasificar,filtrar_mixto
P=ROOT/'resultados'/'balance_intervalos';P.mkdir(parents=True,exist_ok=True)
CASES=('nominal','puerta_oculta','perdida','falla')
COLUMNS=('t_s','q_frio_W','T_amb_C','T_RTD_C','T_NTC_C','T_pared_C','puerta_conocida')

def batch_mediciones(d,i,case):
 physical=2 if case=='falla' else 0;x=d['estados'][physical,i];q=d['potencias'][physical,i];door=d['puertas_muestra'][i];te=float(d['ambiente'][i]);err=d['errores'][physical,:,i,:].T;we=d['pared_error'][physical,i]
 result=[]
 for k in range(4321):
  missing=case=='perdida' and 2160<=k<2220
  val=['']*3 if missing else [str(float(x[k,0]+err[k,0])),str(float(x[k,0]+err[k,1])),str(float(x[k,2]+we[k]))]
  result.append(dict(zip(COLUMNS,[str(k*10),str(float(q[k])),str(te),*val,str(int(door[k])) if case=='nominal' else ''])))
 return result

def extract(r200,r1000):
 if not np.array_equal(r200[:,:14],r1000[:,:14],equal_nan=True):raise ValueError('KF distinto entre tamanos')
 sd=np.sqrt(r200[:,8]);return np.array([[r200[:,3],r200[:,3]-1.96*sd,r200[:,3]+1.96*sd],[r200[:,15],r200[:,17],r200[:,18]],[r1000[:,15],r1000[:,17],r1000[:,18]]])

def main():
 phase=os.environ['FASE_BALANCE'];seed=int(os.environ['SEMILLA_BALANCE']);root_hash=hashlib.sha256((ROOT/'estimadores.py').read_bytes()).hexdigest()
 if phase in ('calibracion','prueba'):
  with np.load(P/f'gemelo_{phase}.npz') as f:d={k:f[k] for k in f.files}
  found=np.flatnonzero(d['semillas']==seed);assert len(found)==1;i=int(found[0]);events=json.loads((P/f'eventos_{phase}.json').read_text(encoding='utf-8'))[i]
 elif phase!='desarrollo':raise ValueError('Fase invalida')
 for case in CASES:
  if phase=='desarrollo':m=leer(ROOT/f'datos/{case}_{seed}_mediciones.csv')
  else:m=batch_mediciones(d,i,case)
  assert len(m)==4321 and all(set(z)==set(COLUMNS) for z in m)
  t0=time.perf_counter_ns();prob,p=clasificar(m);t_class=time.perf_counter_ns()-t0
  output={};clocks={}
  for mode in ('baseline','fisico'):
   fun=filtrar if mode=='baseline' else filtrar_mixto();data=m if mode=='baseline' else prob;result=[];times=[]
   for n in (200,1000):
    clock={'kf_ns':0,'pf_ns':0};r=fun(data,n,990000+seed,tiempos=clock)
    assert np.isfinite(r[:,[2,3,4,5,6,7,8,9,10,14,15,16,17,18,19,20,21]]).all() and np.max(np.abs(r[:,20]-1))<1e-10
    assert np.all((r[:,19]>=1-1e-8)&(r[:,19]<=n+1e-6)) and np.array_equal(r[:,21].astype(bool),(r[:,1]>0)&(r[:,19]<n/2))
    result.append(r);times.append(clock)
   output[mode]=extract(*result);clocks[mode]=np.array([times[0]['kf_ns'],times[0]['pf_ns'],times[1]['pf_ns'],t_class if mode=='fisico' else 0],dtype=np.int64)
  # Solo despues de ambos estimadores se consulta Tp para evaluar.
  if phase=='desarrollo':
   v=leer(ROOT/f'datos/{case}_{seed}_verdad.csv');tp=np.array([float(z['T_producto_C']) for z in v]);events=json.loads((ROOT/f'datos/{case}_{seed}_parametros_verdad.json').read_text(encoding='utf-8'))['eventos_puerta']
  else:tp=d['estados'][2 if case=='falla' else 0,i,:,1].copy()
  times=np.arange(4321)*10;mask=estable(times,events)
  if not mask.any():raise ValueError('Sin muestras estables')
  np.savez_compressed(P/f'filtrado_{phase}_{seed}_{case}.npz',tp=tp,estable=mask,baseline=output['baseline'],fisico=output['fisico'],tiempo_baseline=clocks['baseline'],tiempo_fisico=clocks['fisico'])
  print(phase,seed,case,'terminado',flush=True)
 assert hashlib.sha256((ROOT/'estimadores.py').read_bytes()).hexdigest()==root_hash
if __name__=='__main__':main()
