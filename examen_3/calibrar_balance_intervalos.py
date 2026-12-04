"""Ajusta amplitud fija usando 30 trayectorias y escenarios igualmente ponderados."""
import hashlib,json
from pathlib import Path
import numpy as np
from intervalos_predictivos import ajuste
ROOT=Path(__file__).resolve().parent;P=ROOT/'resultados'/'balance_intervalos'
def main():
 seeds=range(460001,460031);cases=('nominal','puerta_oculta','perdida','falla');groups=[[] for _ in range(3)]
 for seed in seeds:
  for case in cases:
   with np.load(P/f'filtrado_calibracion_{seed}_{case}.npz') as d:
    mask=d['estable'].astype(bool);y=d['tp'];intervals=d['baseline']
    for j in range(3):
     lo,hi=intervals[j,1],intervals[j,2];scores=np.maximum(np.maximum(lo-y,y-hi),0.)
     groups[j].append(scores[mask])
 q={name:{str(int(p*100)):ajuste(groups[j],p) for p in (.85,.9,.95)} for j,name in enumerate(('KF','PF200','PF1000'))}
 files=['estimadores.py','puerta_probabilistica_experimental.py','intervalos_predictivos.py','filtrar_balance_intervalos.py','generar_balance_intervalos.py','evaluar_balance_intervalos.py','PROTOCOLO_BALANCE_INTERVALOS.md']
 out={'metodo':'ampliacion aditiva de scores, peso igual por trayectoria y escenario en puerta estable','semillas_calibracion':list(seeds),'semillas_prueba_pendientes':list(range(470001,470021)),'candidatos':{'fisico':'clasificacion causal aproximada sin variacion Q/R','predictivo':'baseline ampliado por q fijo compartido por escenario'},'niveles':q,'n_trayectorias':30,'n_grupos_escenario':120,'garantia':'empirica; no conformal, sin garantia finita ni condicional','sha256':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in files}}
 (P/'parametros_calibrados.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8')
 print(json.dumps(out,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
