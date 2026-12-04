"""Datos para comparacion controlada; no cambia los generadores originales."""
import importlib.util, json, subprocess, sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parent
OUT=ROOT/'resultados'/'comparacion_controlada'
SEEDS=range(1701,1706)

def load_own():
 sys.path.insert(0,str(PROJECT/'modelo_termico'))
 spec=importlib.util.spec_from_file_location('campana_e2_control',PROJECT/'modelo_termico'/'campana.py')
 mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 return mod

def main():
 OUT.mkdir(exist_ok=True);ref=OUT/'referencia';ref.mkdir(exist_ok=True)
 original=PROJECT/'EXAMEN 3'/'simulador_referencia_examen_3.py'
 for seed in SEEDS:
  for case in ('nominal','puerta_oculta','perdida','falla'):
   subprocess.run([sys.executable,str(original),'--seed',str(seed),'--scenario',case,'--out',str(ref),'--dt','1'],check=True)
 mod=load_own();preparar=mod.preparar
 print('Gemelo propio con parametros fisicos habituales',flush=True)
 variable=mod.simular(list(SEEDS),traza=True)
 def fijo(seeds):
  p,te,doors,inst,coef,noise=preparar(seeds)
  p[:]=mod.BASE
  return p,te,doors,inst,coef,noise
 mod.preparar=fijo
 print('Gemelo propio con parametros termicos fijos',flush=True)
 fixed=mod.simular(list(SEEDS),traza=True)
 assert np.array_equal(fixed['puertas_muestra'],variable['puertas_muestra'])
 assert np.array_equal(fixed['ambiente'],variable['ambiente'])
 assert np.all(fixed['parametros']==mod.BASE)
 for label,d in [('fijo',fixed),('variable',variable)]:
  np.savez_compressed(OUT/f'gemelo_{label}.npz',**{k:d[k] for k in ('estados','potencias','puertas_muestra','ambiente','parametros','errores','pared_error')})
  (OUT/f'eventos_{label}.json').write_text(json.dumps(d['puertas']),encoding='utf-8')
 print('Generacion completada',flush=True)
if __name__=='__main__':main()
