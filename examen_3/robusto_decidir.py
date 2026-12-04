"""Aplica despues de prueba exclusivamente el criterio congelado en protocolo."""
import csv,json
from pathlib import Path
P=Path(__file__).resolve().parent/'resultados/robusto'
r=list(csv.DictReader((P/'resumen_por_escenario.csv').open(encoding='utf8')));delta=list(csv.DictReader((P/'diferencias_pareadas.csv').open(encoding='utf8')));alarms=json.loads((P/'alarmas_estres.json').read_text(encoding='utf8'));result={}
for m in ('KF','PF-200','PF-1000'):
 baseline=[x for x in r if x['metodo']==m and x['segmento']=='estable' and x['estrategia']=='fijo'];rob=[x for x in r if x['metodo']==m and x['segmento']=='estable' and x['estrategia']=='robusto'];worst=min(baseline,key=lambda x:float(x['cobertura_media']))['escenario'];dd=next(x for x in delta if x['metodo']==m and x['segmento']=='estable' and x['escenario']==worst)
 delays=[]
 for seed in (580001,580002,580003):
  a=next(x for x in alarms if x['metodo']==m and x['estrategia']=='anterior' and x['semilla']==seed);b=next(x for x in alarms if x['metodo']==m and x['estrategia']=='robusto' and x['semilla']==seed)
  for da,db in zip(a['demoras_s'],b['demoras_s']):
   if da is not None:delays.append(float('inf') if db is None else db-da)
 checks={'limite_ancho':max(float(x['ancho_maximo']) for x in rob)<=2,'mejora_peor_escenario':float(dd['diferencia_media'])>0,'ic_pareado_inferior_positivo':float(dd['ic95_inferior'])>0,'demora_incremento_max_600s':max(delays,default=0)<=600}
 result[m]={'escenario_peor_baseline':worst,'criterios':checks,'incremento_max_demora_s':max(delays,default=0),'decision':'robusto' if all(checks.values()) else 'fijo','diferencia_pareada':dd}
(P/'decision_final.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8');print(json.dumps(result,indent=2,ensure_ascii=False))
