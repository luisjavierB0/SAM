"""Lotes independientes del gemelo E2; no modifica simulador original."""
import json,os
from pathlib import Path
import numpy as np
from simulador import simular
P=Path(__file__).resolve().parent/'resultados'/'adaptativo';P.mkdir(parents=True,exist_ok=True)
SETS={'desarrollo':range(550001,550021),'calibracion':range(560001,560031),'prueba':range(570001,570031)}
def main():
 phase=os.environ['FASE_ADAPTATIVO'];seeds=list(SETS[phase]);print('Generando',phase,len(seeds),'trayectorias',flush=True);d=simular(seeds,traza=True)
 np.savez_compressed(P/f'gemelo_{phase}.npz',semillas=np.array(seeds),**{k:d[k] for k in ('estados','potencias','puertas_muestra','ambiente','errores','pared_error')})
 (P/f'eventos_{phase}.json').write_text(json.dumps(d['puertas']),encoding='utf-8');print('Lote',phase,'terminado',flush=True)
if __name__=='__main__':main()
