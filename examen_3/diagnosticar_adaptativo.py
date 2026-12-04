"""Relacion entre indicadores observables y error, solo desarrollo."""
import csv,json
from pathlib import Path
import numpy as np
from intervalos_predictivos import ajuste
P=Path(__file__).resolve().parent/'resultados'/'adaptativo'
SEEDS=range(550001,550021);CASES=('nominal','puerta_oculta','perdida','falla');METHODS=('KF','PF200','PF1000');NAMES=('innovacion_sostenida','nis_suavizado','minutos_sin_datos','degeneracion_pf200','degeneracion_pf1000')

def main():
 groups=[[] for _ in NAMES]
 for seed in SEEDS:
  for case in CASES:
   with np.load(P/f'filtrado_desarrollo_{seed}_{case}.npz') as d:
    mask=d['estable'].astype(bool);v=d['indicadores']
    for j in range(len(NAMES)):groups[j].append(np.maximum(v[mask,j],0))
 thresholds=[ajuste(x,.5) for x in groups];rows=[]
 for seed in SEEDS:
  for case in CASES:
   with np.load(P/f'filtrado_desarrollo_{seed}_{case}.npz') as d:
    mask=d['estable'].astype(bool);v=d['indicadores'];tp=d['tp'];r=d['posterior']
    for j,name in enumerate(NAMES):
     risk=v[mask,j];high=risk>=thresholds[j] if thresholds[j]>1e-12 else risk>1e-12
     for k,method in enumerate(METHODS):
      err=np.abs(r[k,0,mask]-tp[mask]);count=int(high.sum());low=int((~high).sum())
      if min(count,low)<20:continue
      avg=float(err.mean());delta=float((err[high].mean()-err[~high].mean())/max(avg,1e-12))
      corr=float(np.corrcoef(risk,err)[0,1]) if np.std(risk)>1e-12 and np.std(err)>1e-12 else 0.
      rows.append(dict(semilla=seed,escenario=case,metodo=method,indicador=name,umbral=thresholds[j],muestras_alto=count,muestras_bajo=low,error_alto=float(err[high].mean()),error_bajo=float(err[~high].mean()),diferencia_normalizada=delta,correlacion=corr))
 with (P/'asociaciones_desarrollo.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 rng=np.random.default_rng(424003);selection=[]
 for j in (0,1):
  vals=[]
  for seed in SEEDS:
   x=[r['diferencia_normalizada'] for r in rows if r['semilla']==seed and r['indicador']==NAMES[j]]
   if not x:raise ValueError('Indicador sin grupos')
   vals.append(float(np.mean(x)))
  vals=np.array(vals);draw=rng.integers(0,len(vals),size=(3000,len(vals)));ci=np.quantile(vals[draw].mean(axis=1),[.025,.975])
  selection.append(dict(indice=j,indicador=NAMES[j],umbral=thresholds[j],asociacion_media=float(vals.mean()),desviacion=float(vals.std(ddof=1)),ic95_inferior=float(ci[0]),ic95_superior=float(ci[1]),diferencias_por_semilla=vals.tolist()))
 selection.sort(key=lambda x:x['asociacion_media'],reverse=True);chosen=selection[0]
 if chosen['umbral']<=1e-8:raise ValueError('Mediana demasiado pequena')
 result={'semillas':list(SEEDS),'ponderacion':'promedio por trayectoria de escenarios y metodos; bootstrap por trayectoria','indicadores':selection,'elegido':chosen,'evidencia_positiva':bool(chosen['ic95_inferior']>0),'umbrales_todos':dict(zip(NAMES,thresholds))}
 (P/'indicador_desarrollo.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(result,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
