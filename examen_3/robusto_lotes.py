"""Lotes de calibracion/prueba, sin cambios al simulador o los filtros."""
import hashlib,json,os,sys,time,importlib.util
from pathlib import Path
import numpy as np
from campana import ROOT,estable
sys.path.insert(0,str(ROOT.parent/'modelo_termico'))
spec=importlib.util.spec_from_file_location('gemelo_robusto',ROOT.parent/'modelo_termico'/'campana.py');gemelo=importlib.util.module_from_spec(spec);spec.loader.exec_module(gemelo);simular=gemelo.simular
from estimadores import filtrar
from filtrar_balance_intervalos import batch_mediciones,extract
P=ROOT/'resultados/robusto';P.mkdir(parents=True,exist_ok=True)
sets={'calibracion':list(range(620001,620041)),'prueba':list(range(630001,630041))};cases=('nominal','puerta_oculta','perdida','falla')
phase=os.environ['FASE_ROBUSTO']
if sys.argv[1]=='generar':
 seeds=sets[phase];print('Generando',phase,flush=True);d=simular(seeds,traza=True)
 np.savez_compressed(P/f'gemelo_{phase}.npz',semillas=np.array(seeds),**{k:d[k] for k in ('estados','potencias','puertas_muestra','ambiente','errores','pared_error')});(P/f'eventos_{phase}.json').write_text(json.dumps(d['puertas']),encoding='utf8');print('Generado',phase,flush=True)
elif sys.argv[1]=='filtrar':
 with np.load(P/f'gemelo_{phase}.npz') as f:d={k:f[k] for k in f.files}
 events=json.loads((P/f'eventos_{phase}.json').read_text(encoding='utf8'));h=hashlib.sha256((ROOT/'estimadores.py').read_bytes()).hexdigest()
 for seed in map(int,os.environ['SEMILLAS_ROBUSTO'].split(',')):
  ii=np.flatnonzero(d['semillas']==seed);assert len(ii)==1;i=int(ii[0])
  for case in cases:
   m=batch_mediciones(d,i,case);assert all('T_producto_C' not in z and 'puerta_real' not in z for z in m);rr=[];clocks=[]
   for n in (200,1000):
    clock={'kf_ns':0,'pf_ns':0};r=filtrar(m,n,1000000+seed,tiempos=clock)
    assert np.isfinite(r[:,[2,3,4,5,6,7,8,9,10,14,15,16,17,18,19,20,21]]).all() and np.max(np.abs(r[:,20]-1))<1e-10
    assert np.array_equal(r[:,21].astype(bool),(r[:,1]>0)&(r[:,19]<n/2));rr.append(r);clocks.append(clock)
   post=extract(*rr);tp=d['estados'][2 if case=='falla' else 0,i,:,1].copy();stable=estable(np.arange(len(tp))*10,events[i]);assert stable.any()
   np.savez_compressed(P/f'filtrado_{phase}_{seed}_{case}.npz',tp=tp,estable=stable,posterior=post,tiempos=np.array([clocks[0]['kf_ns'],clocks[0]['pf_ns'],clocks[1]['pf_ns']]))
   print(phase,seed,case,flush=True)
 assert hashlib.sha256((ROOT/'estimadores.py').read_bytes()).hexdigest()==h
else:raise ValueError('Comando invalido')

