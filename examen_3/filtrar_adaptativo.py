"""Filtra E2 y calcula indicadores causales antes de consultar la verdad."""
import hashlib,json,os,time
from pathlib import Path
import numpy as np
from campana import ROOT,estable
from estimadores import filtrar
from filtrar_balance_intervalos import batch_mediciones,extract
from calibracion_adaptativa import indicadores
P=ROOT/'resultados'/'adaptativo'

def main():
 phase=os.environ['FASE_ADAPTATIVO'];seeds=[int(z) for z in os.environ['SEMILLAS_ADAPTATIVO'].split(',')]
 with np.load(P/f'gemelo_{phase}.npz') as f:d={k:f[k] for k in f.files}
 events=json.loads((P/f'eventos_{phase}.json').read_text(encoding='utf-8'));h=hashlib.sha256((ROOT/'estimadores.py').read_bytes()).hexdigest()
 for seed in seeds:
  found=np.flatnonzero(d['semillas']==seed);assert len(found)==1;i=int(found[0])
  for case in ('nominal','puerta_oculta','perdida','falla'):
   m=batch_mediciones(d,i,case);assert len(m)==4321 and not any(k in m[0] for k in ('T_producto_C','puerta_real'))
   results=[];clocks=[]
   for n in (200,1000):
    clock={'kf_ns':0,'pf_ns':0};r=filtrar(m,n,1000000+seed,tiempos=clock)
    assert np.isfinite(r[:,[2,3,4,5,6,7,8,9,10,14,15,16,17,18,19,20,21]]).all()
    assert np.max(np.abs(r[:,20]-1))<1e-10 and np.all((r[:,19]>=1-1e-8)&(r[:,19]<=n+1e-6))
    assert np.array_equal(r[:,21].astype(bool),(r[:,1]>0)&(r[:,19]<n/2));results.append(r);clocks.append(clock)
   start=time.perf_counter_ns();feat=indicadores(m,*results);feature_ns=time.perf_counter_ns()-start;post=extract(*results)
   # Verdad y puerta real solo para evaluar, despues de filtrar e indicadores.
   tp=d['estados'][2 if case=='falla' else 0,i,:,1].copy();stable=estable(np.arange(len(tp))*10,events[i])
   assert stable.any();clock=np.array([clocks[0]['kf_ns'],clocks[0]['pf_ns'],clocks[1]['pf_ns'],feature_ns],dtype=np.int64)
   np.savez_compressed(P/f'filtrado_{phase}_{seed}_{case}.npz',tp=tp,estable=stable,posterior=post,indicadores=feat,tiempos=clock)
   print(phase,seed,case,'terminado',flush=True)
 assert hashlib.sha256((ROOT/'estimadores.py').read_bytes()).hexdigest()==h
if __name__=='__main__':main()
