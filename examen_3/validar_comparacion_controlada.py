"""Autocontroles de trazabilidad y emparejamiento de la comparacion."""
import csv,hashlib,json
from pathlib import Path
import numpy as np
from verificar_comparacion_controlada import *
P=Path(__file__).resolve().parent/'resultados'/'comparacion_controlada'
def read(name):
 with (P/name).open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
r=read('detalle.csv');t=read('tabla_comparativa.csv');g=read('control_gaussiano.csv')
assert len(r)==720 and len(t)==144 and len(g)==15
assert {int(x['semilla']) for x in r}==set(range(1701,1706))
assert len({(x['semilla'],x['condicion'],x['escenario'],x['metodo'],x['segmento']) for x in r})==720
assert all(0<=float(x['cobertura'])<=1 and float(x['ancho'])>=0 and float(x['rmse'])>=0 for x in r+g)
for row in r:
 if row['metodo']!='KF':
  n=int(row['metodo'][2:]);assert 1-1e-8<=float(row['neff_medio'])<=n+1e-6
  assert 0<=float(row['frecuencia_remuestreo'])<=1
config=json.loads((P/'configuracion.json').read_text(encoding='utf-8'))
assert hashlib.sha256((P.parent.parent/'estimadores.py').read_bytes()).hexdigest()==config['hash_estimadores']
for seed in range(1701,1706):
 for method in ('KF','PF200','PF1000'):
  for segment in ('global','estable'):
   a=next(x for x in r if x['semilla']==str(seed) and x['escenario']=='nominal' and x['condicion']=='B_fijo_puerta' and x['metodo']==method and x['segmento']==segment)
   b=next(x for x in r if x['semilla']==str(seed) and x['escenario']=='nominal' and x['condicion']=='B_fijo_modo_oficial' and x['metodo']==method and x['segmento']==segment)
   assert all(a[k]==b[k] for k in ('rmse','sesgo','cobertura','ancho','varianza'))
print('720 filas unicas, semillas, limites, igualdad nominal y huella del estimador: aprobados')
