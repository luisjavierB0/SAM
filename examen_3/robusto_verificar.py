import csv,hashlib,json
from pathlib import Path
from campana import ROOT
P=ROOT/'resultados/robusto';manifest=json.loads((P/'manifiesto.json').read_text(encoding='utf8'))
for name,h in manifest.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h,name
p=json.loads((P/'parametros_congelados.json').read_text(encoding='utf8'));assert len(p['semillas_calibracion'])==len(p['semillas_prueba'])==40 and not set(p['semillas_calibracion'])&set(p['semillas_prueba'])
for m,v in p['metodos'].items():assert v['robusto']>=v['anterior'] and v['robusto']>=max(v['q95_por_escenario'].values())
rows=list(csv.DictReader((P/'metricas_por_trayectoria.csv').open(encoding='utf8')));assert len(rows)==4320
for r in rows:assert 0<=float(r['cobertura'])<=1 and int(r['fallas_numericas'])==0
for m in p['metodos']:
 for case in ('nominal','puerta_oculta','perdida','falla'):
  for seed in p['semillas_prueba']:
   r=[x for x in rows if x['metodo']==m and x['escenario']==case and x['semilla']==str(seed) and x['segmento']=='estable'];assert len(r)==3
   assert len({x['rmse'] for x in r})==1 and len({x['sesgo'] for x in r})==1
   v={x['estrategia']:float(x['cobertura']) for x in r};assert v['robusto']>=v['fijo']-1e-12
print('Congelacion, semillas, q, 4320 resultados, centros identicos y monotonicidad: aprobados')
