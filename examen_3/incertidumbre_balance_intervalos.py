"""Incertidumbre por trayectorias: bootstrap y cota acotada conservadora."""
import csv
from collections import defaultdict
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent/'resultados'/'balance_intervalos'
def read(p):
 with p.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
def write(path,rows):
 keys=list(dict.fromkeys(k for r in rows for k in r))
 with path.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
def main():
 rows=read(P/'prueba_detalle.csv');group=defaultdict(list)
 for x in rows:group[(x['escenario'],x['metodo'],x['condicion'],x['segmento'])].append(x)
 radius=float(np.sqrt(np.log(40)/(2*20)));out=[]
 for key,values in group.items():
  z=np.array([float(v['cobertura']) for v in values]);assert len(z)==20
  row=dict(zip(('escenario','metodo','condicion','segmento'),key));row.update(trayectorias=20,cobertura_media=float(z.mean()),hoeffding95_inferior=max(0.,float(z.mean())-radius),hoeffding95_superior=min(1.,float(z.mean())+radius),bootstrap_degenerado=bool(np.ptp(z)<1e-15),nota='Cota puntual no simultanea; bootstrap degenerado no implica certeza')
  out.append(row)
 write(P/'incertidumbre_coberturas.csv',out)
 # Cada semilla aporta una media de sus cuatro escenarios; preserva el emparejamiento.
 by=defaultdict(list)
 for x in rows:by[(int(x['semilla']),x['metodo'],x['condicion'],x['segmento'])].append(x)
 seedrows=[]
 for key,vals in by.items():
  assert len(vals)==4
  z=dict(zip(('semilla','metodo','condicion','segmento'),key))
  for col in ('cobertura','rmse','sesgo','ancho_medio','indeterminadas'):z[col]=float(np.mean([float(v[col]) for v in vals]))
  seedrows.append(z)
 write(P/'global_por_trayectoria.csv',seedrows)
 pools=defaultdict(list)
 for z in seedrows:pools[(z['metodo'],z['condicion'],z['segmento'])].append(z)
 rng=np.random.default_rng(990713);res=[]
 for key,vals in pools.items():
  assert len(vals)==20;r=dict(zip(('metodo','condicion','segmento'),key));r['trayectorias']=20
  for col in ('cobertura','rmse','sesgo','ancho_medio','indeterminadas'):
   z=np.array([v[col] for v in vals]);r[col+'_media']=float(z.mean());r[col+'_sd']=float(z.std(ddof=1))
   if col=='cobertura':
    ix=rng.integers(0,20,size=(2000,20));ci=np.quantile(z[ix].mean(axis=1),[.025,.975]);r['bootstrap_ic95_inferior']=float(ci[0]);r['bootstrap_ic95_superior']=float(ci[1]);r['bootstrap_degenerado']=bool(np.ptp(z)<1e-15);r['hoeffding95_inferior']=max(0.,float(z.mean())-radius);r['hoeffding95_superior']=min(1.,float(z.mean())+radius)
  res.append(r)
 write(P/'global_resumen.csv',res)
 print('Cotas por trayectoria:',len(out),'grupos; resumen agrupado:',len(res),'grupos; radio conservador',radius)
if __name__=='__main__':main()
