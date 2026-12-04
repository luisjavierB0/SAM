import csv,json
import numpy as np
from campana import ROOT
from calibracion_adaptativa import amplitud
P=ROOT/'resultados/adaptativo';cfg=json.loads((P/'parametros_adaptativos.json').read_text(encoding='utf8'));agg={}
for seed in cfg['semillas_prueba']:
 for case in ('nominal','puerta_oculta','perdida','falla'):
  with np.load(P/f'filtrado_prueba_{seed}_{case}.npz') as f:d={k:f[k] for k in f.files}
  y=d['tp'];mask=d['estable']
  for j,method in enumerate(('KF','PF-200','PF-1000')):
   for s in ('posterior','fijo','niveles','normalizado'):
    q=amplitud(d['indicadores'],method,cfg,s);lo=d['posterior'][j,1]-q;hi=d['posterior'][j,2]+q
    for extra in (0,.025,.05,.1,.2,.3):
     l=lo-extra;h=hi+extra;w=h-l;agg.setdefault((case,method,s,extra),[]).append((float(((l<=y)&(y<=h))[mask].mean()),float(w[mask].mean()),float(w[mask].max()),float((w[mask]<=2).mean())))
rows=[]
for (case,m,s,x),v in agg.items():
 a=np.asarray(v);rows.append(dict(escenario=case,metodo=m,estrategia=s,extra_por_extremo=x,trayectorias=len(a),cobertura_media=float(a[:,0].mean()),cobertura_sd=float(a[:,0].std(ddof=1)),ancho_medio=float(a[:,1].mean()),ancho_maximo=float(a[:,2].max()),proporcion_le2=float(a[:,3].mean())))
with (P/'curvas_cobertura_ancho.csv').open('w',encoding='utf8',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print(len(rows),'puntos descriptivos; no seleccionan configuracion')
