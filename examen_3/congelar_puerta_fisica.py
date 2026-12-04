"""Congela el candidato SOLO si cumple el protocolo de desarrollo."""
import csv,hashlib,json
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
from campana import ROOT
out=ROOT/'resultados'/'puerta_fisica'
with (out/'detalle_desarrollo.csv').open(newline='',encoding='utf-8') as f:rows=list(csv.DictReader(f))
with (out/'anchos_maximos_desarrollo.csv').open(newline='',encoding='utf-8') as f:width=list(csv.DictReader(f))
assert len(rows)==240 and len(width)==60

def mean(method,mode,case,col):
 x=[float(r[col]) for r in rows if r['metodo']==method and r['modo']==mode and r['escenario'] in case and r['segmento']=='global']
 assert len(x)==5*len(case)
 return float(np.mean(x))
hidden=('puerta_oculta','perdida','falla')
crit={}
for met in ('KF','PF200','PF1000'):
 for col in ('rmse','cobertura'):
  crit[f'{met}_{col}_original']=mean(met,'original',hidden,col);crit[f'{met}_{col}_detector']=mean(met,'detector',hidden,col)
crit['KF_rmse_puerta_original']=mean('KF','original',('puerta_oculta',),'rmse')
crit['KF_rmse_puerta_detector']=mean('KF','detector',('puerta_oculta',),'rmse')
crit['KF_cobertura_puerta_original']=mean('KF','original',('puerta_oculta',),'cobertura')
crit['KF_cobertura_puerta_detector']=mean('KF','detector',('puerta_oculta',),'cobertura')
crit['max_ancho_estable_C']=max(float(x['maximo']) for x in width)
assert crit['KF_rmse_puerta_detector']<=.8*crit['KF_rmse_puerta_original']
assert crit['KF_cobertura_puerta_detector']>=crit['KF_cobertura_puerta_original']
for met in ('PF200','PF1000'):
 assert crit[f'{met}_cobertura_detector']>=crit[f'{met}_cobertura_original']-.05
 assert crit[f'{met}_rmse_detector']<=1.1*crit[f'{met}_rmse_original']
assert crit['max_ancho_estable_C']<=2
for met in ('KF','PF200','PF1000'):
 for col in ('rmse','cobertura'):
  assert mean(met,'original',('nominal',),col)==mean(met,'detector',('nominal',),col)
files=[ROOT/'detector_puerta_fisica.py',ROOT/'estimadores.py',ROOT/'simulador.py',ROOT/'evaluar_puerta_fisica.py',ROOT/'PROTOCOLO_PUERTA_FISICA.md',ROOT.parent/'modelo_termico'/'campana.py']
manifest={'fecha_utc':datetime.now(timezone.utc).isoformat(),'protocolo':'Candidato seleccionado con 501-505; 601-605 aun sin generar ni consultar','criterios_desarrollo':crit,'sha256':{str(p.relative_to(ROOT.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}}
(out/'congelacion_antes_601.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(manifest,indent=2))
