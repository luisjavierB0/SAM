"""Diagnostico de los puntajes de puerta; umbral 0,5 solo para reportar eventos."""
import csv,json
from pathlib import Path
import numpy as np
from campana import ROOT,leer
from puerta_probabilistica_experimental import clasificar
P=ROOT/'resultados'/'remuestreo_avanzado';base=P/'datos_independientes';rows=[]
for seed in range(3201,3206):
 for case in ('puerta_oculta','perdida','falla'):
  m=leer(base/f'{case}_{seed}_mediciones.csv');_,prob=clasificar(m)
  v=leer(base/f'{case}_{seed}_verdad.csv');actual=np.array([int(z['puerta_real']) for z in v]);pred=prob>=.5;t=np.arange(len(v))*10
  events=json.loads((base/f'{case}_{seed}_parametros_verdad.json').read_text(encoding='utf-8'))['eventos_puerta'];delays=[]
  for start,end in events:
   ix=np.flatnonzero((t>=start)&(t<end)&pred);delays.append(None if not len(ix) else float(t[ix[0]]-start))
  starts=np.flatnonzero(pred&np.r_[True,~pred[:-1]]);fp_events=0
  for start in starts:
   end=start+1
   while end<len(pred) and pred[end]:end+=1
   fp_events+=int(not actual[start:end].any())
  rows.append(dict(semilla=seed,escenario=case,eventos=len(events),omitidos=sum(x is None for x in delays),demora_media_s=float(np.mean([x for x in delays if x is not None])) if any(x is not None for x in delays) else '',fp_eventos=fp_events,tp=int(np.sum(pred&(actual==1))),fp=int(np.sum(pred&(actual==0))),fn=int(np.sum(~pred&(actual==1))),tn=int(np.sum(~pred&(actual==0))),puerta_abierta_durante_perdida=int(actual[2160:2220].sum()) if case=='perdida' else ''))
  print(seed,case,'terminado',flush=True)
with (P/'clasificacion_independiente.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
