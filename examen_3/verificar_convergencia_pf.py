"""Comprueba trazabilidad, muestras independientes y baseline congelado."""
import csv,hashlib,json
from pathlib import Path
from collections import Counter
import numpy as np
P=Path(__file__).resolve().parent/'resultados'/'convergencia_pf';ROOT=P.parent.parent
with (P/'gauss_detalle.csv').open(newline='',encoding='utf-8') as f:g=list(csv.DictReader(f))
assert len(g)==424 and {int(x['semilla']) for x in g}==set(range(2101,2121))
for n in (200,1000,5000,10000):
 rows=[x for x in g if int(x['particulas'])==n and x['modo']=='original' and x['segmento']=='global' and x['replica']=='0']
 assert len(rows)==(20 if n<=1000 else 5)
for n in (200,1000):
 rows=[x for x in g if int(x['particulas'])==n and x['modo']=='orden_tp' and x['segmento']=='global' and x['replica']=='0'];assert len(rows)==20
for r in g:
 assert 0<=float(r['cobertura'])<=1 and float(r['var_pf'])>=0 and float(r['ancho'])>=0
 assert 1-1e-8<=float(r['neff'])<=int(r['particulas'])+1e-6
with (P/'independiente_detalle.csv').open(newline='',encoding='utf-8') as f:r=list(csv.DictReader(f))
assert len(r)==120 and {int(x['semilla']) for x in r}==set(range(2201,2206))
assert {x['escenario'] for x in r}=={'nominal','puerta_oculta','perdida','falla'}
assert {x['modo'] for x in r}=={'baseline','original'} and all(int(x['fallas'])==0 for x in r)
assert max(float(x['ancho_max']) for x in r if x['segmento']=='estable')<=2
manifest=json.loads((P/'congelacion.json').read_text(encoding='utf-8'))
assert manifest['decision']=='original'
for f,h in manifest['sha256'].items():assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==h
print('424 filas gaussianas, 20 trayectorias principales, 5 de referencia y 120 filas independientes: aprobadas')
print('Pesos/Neff, ancho estable, separacion de semillas y huellas congeladas: aprobados')
