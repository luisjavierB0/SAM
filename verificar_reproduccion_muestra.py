"""Regenera una semilla y compara métricas persistidas, sin escribir resultados."""
import csv,importlib.util,sys
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'examen_3'))
from campana import estable
from estimadores import filtrar
from filtrar_balance_intervalos import batch_mediciones,extract
sys.path.insert(0,str(R/'modelo_termico'));spec=importlib.util.spec_from_file_location('gemelo_repro',R/'modelo_termico/campana.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
seed=630001;d=g.simular([seed],traza=True);cfg=__import__('json').loads((R/'examen_3/resultados/robusto/parametros_congelados.json').read_text(encoding='utf8'));rows=list(csv.DictReader((R/'examen_3/resultados/robusto/metricas_por_trayectoria.csv').open(encoding='utf8')))
for case in ('nominal','puerta_oculta','perdida','falla'):
 m=batch_mediciones(d,0,case);a=filtrar(m,200,1000000+seed);b=filtrar(m,1000,1000000+seed);post=extract(a,b);y=d['estados'][2 if case=='falla' else 0,0,:,1];stable=estable(np.arange(len(y))*10,d['puertas'][0])
 for j,method in enumerate(('KF','PF-200','PF-1000')):
  mean,lo,hi=post[j];err=mean-y
  for typ,q in [('posterior',0),('fijo',cfg['metodos'][method]['anterior']),('robusto',cfg['metodos'][method]['robusto'])]:
   rec=next(r for r in rows if r['semilla']==str(seed) and r['escenario']==case and r['metodo']==method and r['estrategia']==typ and r['segmento']=='estable')
   values={'rmse':np.sqrt(np.mean(err[stable]**2)),'sesgo':np.mean(err[stable]),'cobertura':np.mean(((lo-q<=y)&(y<=hi+q))[stable]),'ancho_medio':np.mean((hi-lo+2*q)[stable]),'ancho_maximo':np.max((hi-lo+2*q)[stable])}
   for key,v in values.items():assert np.isclose(v,float(rec[key]),rtol=1e-9,atol=1e-9),(case,method,typ,key,v,rec[key])
 print(case,'reproducido',flush=True)
print('Semilla 630001: escenarios, tres estimadores y tres intervalos reproducidos; costo no es determinista')
