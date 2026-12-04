"""Resume metricas por trayectoria; no trata tiempos como independientes."""
import csv,sys
from collections import defaultdict
import numpy as np
from campana import ROOT
p=ROOT/'resultados'/'puerta_fisica';grupo=sys.argv[1] if len(sys.argv)>1 else 'desarrollo'
with (p/f'detalle_{grupo}.csv').open(newline='',encoding='utf-8') as f: datos=list(csv.DictReader(f))
groups=defaultdict(list)
for r in datos:groups[(r['escenario'],r['modo'],r['metodo'],r['segmento'])].append(r)
cols=('rmse','sesgo','cobertura','ancho','varianza','neff','ancestros','remuestreos','nis_global','innov_rtd_media','innov_rtd_lag1','costo_us','ancho_max')
res=[]
for key,rows in groups.items():
 d=dict(zip(('escenario','modo','metodo','segmento'),key));d['trayectorias']=len(rows)
 for c in cols:
  x=[float(r[c]) for r in rows if r.get(c,'') not in ('',None)]
  if x:d[c+'_media']=float(np.mean(x));d[c+'_sd']=float(np.std(x,ddof=1)) if len(x)>1 else 0.;d[c+'_min']=min(x);d[c+'_max']=max(x)
 res.append(d)
fields=list(dict.fromkeys(k for r in res for k in r))
with (p/f'resumen_{grupo}.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(res)
