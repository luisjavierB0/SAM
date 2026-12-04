"""Verifica separacion, ampliacion, frontera e incertidumbre por trayectoria."""
import csv,hashlib,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from intervalos_predictivos import ampliar,ajuste
ROOT=Path(__file__).resolve().parent;P=ROOT/'resultados'/'balance_intervalos'
def read(name):
 with (P/name).open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
def main():
 params=json.loads((P/'parametros_calibrados.json').read_text(encoding='utf-8'))
 assert params['semillas_calibracion']==list(range(460001,460031)) and params['semillas_prueba_pendientes']==list(range(470001,470021))
 assert set(params['semillas_calibracion']).isdisjoint(params['semillas_prueba_pendientes'])
 for file,h in params['sha256'].items():assert hashlib.sha256((ROOT/file).read_bytes()).hexdigest()==h,file
 for met in ('KF','PF200','PF1000'):
  q=[params['niveles'][met][str(p)] for p in (85,90,95)];assert 0<=q[0]<=q[1]<=q[2]
 train=[[] for _ in range(3)]
 for seed in range(460001,460031):
  for case in ('nominal','puerta_oculta','perdida','falla'):
   with np.load(P/f'filtrado_calibracion_{seed}_{case}.npz') as z:
    mask=z['estable'].astype(bool);y=z['tp'];v=z['baseline']
    for i in range(3):train[i].append(np.maximum(np.maximum(v[i,1]-y,y-v[i,2]),0.)[mask])
 for i,met in enumerate(('KF','PF200','PF1000')):
  for prob in (.85,.9,.95):assert np.isclose(ajuste(train[i],prob),params['niveles'][met][str(round(prob*100))],rtol=0,atol=1e-12)
 rows=read('prueba_detalle.csv');summary=read('prueba_resumen.csv');unc=read('incertidumbre_coberturas.csv');fr=read('frontera_detalle.csv');fw=read('ancho_requerido_prueba.csv')
 assert len(rows)==3600 and len(summary)==len(unc)==180 and len(fr)==9120 and len(fw)==24
 assert {int(r['semilla']) for r in rows}==set(range(470001,470021)) and all(int(r['fallas'])==0 for r in rows)
 assert len({(r['semilla'],r['escenario'],r['metodo'],r['condicion'],r['segmento']) for r in rows})==3600
 for x in rows:
  assert all(np.isfinite(float(x[k])) for k in ('rmse','sesgo','cobertura','ancho_medio','ancho_p95','ancho_max','proporcion_ancho_le2','costo_us'))
  assert 0<=float(x['cobertura'])<=1 and 0<=float(x['proporcion_ancho_le2'])<=1 and float(x['ancho_max'])>=float(x['ancho_p95'])-1e-12
 for r in fw:assert float(r['ancho_empirico_85'])<=float(r['ancho_empirico_90'])<=float(r['ancho_empirico_95'])
 for met in ('KF','PF200','PF1000'):
  for seed in range(470001,470021):
   for case in ('nominal','puerta_oculta','perdida','falla'):
    x=[next(z for z in rows if int(z['semilla'])==seed and z['escenario']==case and z['metodo']==met and z['segmento']=='estable' and z['condicion']=='predictivo'+str(p)) for p in (85,90,95)]
    original=next(z for z in rows if int(z['semilla'])==seed and z['escenario']==case and z['metodo']==met and z['segmento']=='estable' and z['condicion']=='baseline')
    assert all(float(z['rmse'])==float(original['rmse']) and float(z['sesgo'])==float(original['sesgo']) for z in x)
    assert all(float(x[i]['cobertura'])<=float(x[i+1]['cobertura'])+1e-12 and float(x[i]['ancho_medio'])<=float(x[i+1]['ancho_medio'])+1e-12 for i in (0,1))
 with np.load(P/'filtrado_prueba_470001_puerta_oculta.npz') as d:
  y=d['tp'];mask=d['estable'].astype(bool)
  for i,met in enumerate(('KF','PF200','PF1000')):
   center,lo,hi=d['baseline'][i];l,h=ampliar(lo,hi,params['niveles'][met]['95'])
   z=next(z for z in rows if z['semilla']=='470001' and z['escenario']=='puerta_oculta' and z['metodo']==met and z['segmento']=='estable' and z['condicion']=='predictivo95')
   assert np.isclose(float(z['cobertura']),np.mean((l[mask]<=y[mask])&(y[mask]<=h[mask]))) and np.isclose(float(z['ancho_max']),np.max((h-l)[mask]))
 groups=defaultdict(list)
 for z in fr:groups[(z['semilla'],z['escenario'],z['metodo'],z['condicion'])].append(z)
 assert len(groups)==480
 for vals in groups.values():
  seq=sorted(vals,key=lambda z:float(z['ancho']));assert len(seq)==19 and all(float(seq[i]['cobertura'])<=float(seq[i+1]['cobertura'])+1e-12 for i in range(18))
 deg=[x for x in unc if x['bootstrap_degenerado']=='True'];assert deg and all(float(x['hoeffding95_inferior'])<float(x['hoeffding95_superior']) for x in deg)
 alarms=json.loads((P/'alarmas_prueba.json').read_text(encoding='utf-8'));assert len(alarms)==1200
 print('Calibracion/prueba disjuntas, parametros inalterados, 3600 metricas y 9120 puntos: aprobados')
 print('Anchos sin recorte, monotonicidad, bootstrap degenerado y alarmas: aprobados')
if __name__=='__main__':main()
