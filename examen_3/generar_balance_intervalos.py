"""Genera un lote reproducible del gemelo E2 sin reescribir el simulador."""
import json,os
from pathlib import Path
import numpy as np
from simulador import simular
P=Path(__file__).resolve().parent/'resultados'/'balance_intervalos';P.mkdir(parents=True,exist_ok=True)
def main():
 phase=os.environ['FASE_BALANCE'];seeds=list(range(460001,460031)) if phase=='calibracion' else list(range(470001,470021)) if phase=='prueba' else None
 if seeds is None:raise ValueError('Fase desconocida')
 print('Generando',phase,len(seeds),'trayectorias',flush=True);d=simular(seeds,traza=True)
 np.savez_compressed(P/f'gemelo_{phase}.npz',semillas=np.array(seeds),**{k:d[k] for k in ('estados','potencias','puertas_muestra','ambiente','errores','pared_error')})
 (P/f'eventos_{phase}.json').write_text(json.dumps(d['puertas']),encoding='utf-8')
 print('Lote',phase,'terminado',flush=True)
if __name__=='__main__':main()
