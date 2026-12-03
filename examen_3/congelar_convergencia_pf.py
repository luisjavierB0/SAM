"""Congela decision usando exclusivamente los resultados de desarrollo."""
import csv,hashlib,json
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent;P=ROOT/'resultados'/'convergencia_pf'
def read(p):
 with p.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
g=read(P/'gauss_resumen.csv');d=read(P/'desarrollo_detalle.csv');result={}
for n in ('200','1000'):
 a=next(x for x in g if x['particulas']==n and x['modo']=='original' and x['segmento']=='global');b=next(x for x in g if x['particulas']==n and x['modo']=='orden_tp' and x['segmento']=='global')
 result[f'gauss_{n}']={'var_ratio_baseline':float(a['razon_var_media']),'var_ratio_candidato':float(b['razon_var_media']),'error_kf_baseline':float(a['diferencia_media_kf_media']),'error_kf_candidato':float(b['diferencia_media_kf_media'])}
 for mode in ('original','orden_tp'):
  rows=[x for x in d if x['metodo']=='PF'+n and x['modo']==mode and x['segmento']=='global'];assert len(rows)==20
  result[f'gemelo_{n}_{mode}']={'rmse':float(np.mean([float(x['rmse']) for x in rows])),'cobertura':float(np.mean([float(x['cobertura']) for x in rows]))}
checks=[]
for n in ('200','1000'):
 x=result[f'gauss_{n}'];a=result[f'gemelo_{n}_original'];b=result[f'gemelo_{n}_orden_tp']
 checks.extend([abs(1-x['var_ratio_candidato'])<abs(1-x['var_ratio_baseline']),x['error_kf_candidato']<=1.1*x['error_kf_baseline'],b['rmse']<=1.1*a['rmse'],b['cobertura']>=a['cobertura']-.05])
assert not all(checks), 'El protocolo seleccionaria al candidato; revisar antes de congelar'
files=['estimadores.py','convergencia_pf.py','evaluar_convergencia_gemelo.py','PROTOCOLO_CONVERGENCIA_PF.md']
manifest={'utc':datetime.now(timezone.utc).isoformat(),'semillas_desarrollo_gauss':list(range(2101,2121)),'semillas_desarrollo_gemelo':list(range(501,506)),'semillas_independientes_pendientes':list(range(2201,2206)),'decision':'original','criterios':[bool(x) for x in checks],'resultados':result,'sha256':{f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in files}}
(P/'congelacion.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(manifest,ensure_ascii=False,indent=2))
