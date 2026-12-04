"""Verifica integridad estadistica, configuracion congelada y aislamiento."""
import csv,json,hashlib
from collections import Counter
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent;P=ROOT/'resultados'/'remuestreo_avanzado'
def read(path):
 with path.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
def main():
 g=read(P/'gauss_detalle.csv');assert len(g)==485
 assert {int(x['semilla']) for x in g}==set(range(3101,3121))
 assert Counter(int(x['n']) for x in g)=={200:240,1000:240,5000:5}
 for seed in range(3101,3121):
  a=[x for x in g if int(x['semilla'])==seed]
  assert max(float(z['rmse_kf']) for z in a)-min(float(z['rmse_kf']) for z in a)<1e-12
  assert max(float(z['cobertura_kf']) for z in a)-min(float(z['cobertura_kf']) for z in a)<1e-12
 for x in g:
  assert 0<=float(x['cobertura'])<=1 and 0<=float(x['frecuencia'])<=1 and 1-1e-8<=float(x['neff'])<=int(x['n'])+1e-6
 r=read(P/'independiente_detalle.csv');assert len(r)==480
 assert {int(x['seed']) for x in r}==set(range(3201,3206)) and all(int(x['fallas'])==0 for x in r)
 assert len({(x['seed'],x['escenario'],x['metodo'],x['configuracion'],x['segmento']) for x in r})==480
 for x in r:
  assert np.isfinite([float(x[k]) for k in ('rmse','sesgo','cobertura','ancho','ancho_max','tiempo_us')]).all()
  assert 0<=float(x['cobertura'])<=1 and float(x['rmse'])>=0 and float(x['ancho'])>=0
  if x['metodo'].startswith('PF'):
   n=int(x['metodo'][2:]);assert 1-1e-8<=float(x['neff'])<=n+1e-6 and 0<=float(x['frecuencia'])<=1
 assert max(float(x['ancho_max']) for x in r if x['segmento']=='estable')<=2
 for seed in range(3201,3206):
  for met in ('KF','PF200','PF1000'):
   for seg in ('global','estable','perturbada'):
    a=next(z for z in r if int(z['seed'])==seed and z['escenario']=='nominal' and z['metodo']==met and z['configuracion']=='baseline' and z['segmento']==seg)
    b=next(z for z in r if int(z['seed'])==seed and z['escenario']=='nominal' and z['metodo']==met and z['configuracion']=='puerta_prob_exploratoria' and z['segmento']==seg)
    assert all(abs(float(a[k])-float(b[k]))<1e-10 for k in ('rmse','sesgo','cobertura','ancho'))
 m=json.loads((P/'congelacion.json').read_text(encoding='utf-8'));assert not m['pf_elegible_adopcion'] and not m['puerta_prob_elegible_conjunta']
 for path,expected in m['sha256'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expected,path
 print('485 ensayos gaussianos, 480 registros independientes, semillas, pesos y Neff: aprobados')
 print('Puerta nominal conocida, escenarios, anchos, integridad numerica y huellas congeladas: aprobados')
if __name__=='__main__':main()
