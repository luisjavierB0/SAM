"""Congela el baseline y experimentos no adoptables antes de 3201-3205."""
import csv,hashlib,json
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent;P=ROOT/'resultados'/'remuestreo_avanzado'
def read(path):
 with path.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
pre=json.loads((P/'preseleccion.json').read_text(encoding='utf-8'));assert not pre['hay_candidato_elegible']
exp=next(x for x in pre['preseleccion'] if x['metodo']=='estratificado' and x['umbral']==.75)
assert not exp['cumple']
base=[];door=[];pfs=[]
for seed in range(501,506):
 base.extend(read(P/f'desarrollo_gemelo_{seed}.csv'));door.extend(read(P/f'puerta_prob_{seed}.csv'));pfs.extend(read(P/f'puerta_prob_pf_desarrollo_{seed}.csv'))
cases=('puerta_oculta','perdida','falla');checks=[];summary={}
for case in cases:
 vals={}
 for mode in ('original','probabilistico'):
  z=[x for x in door if x['escenario']==case and x['modo']==mode and x['segmento']=='global'];assert len(z)==5
  vals[mode]={k:float(np.mean([float(r[k]) for r in z])) for k in ('rmse','cobertura','nis')}
 a,b=vals['original'],vals['probabilistico'];checks.extend([b['cobertura']>=a['cobertura']-.05,b['rmse']<=1.1*a['rmse']]);summary['KF_'+case]=vals
orig=np.mean([summary['KF_'+c]['original']['rmse'] for c in cases]);new=np.mean([summary['KF_'+c]['probabilistico']['rmse'] for c in cases]);checks.append(new<=.9*orig)
checks.append(abs(np.mean([summary['KF_'+c]['probabilistico']['nis'] for c in cases])-3)<abs(np.mean([summary['KF_'+c]['original']['nis'] for c in cases])-3))
kf_ok=all(checks)
pf_checks=[]
for met in ('PF200','PF1000'):
 ag=[];bg=[]
 for case in cases:
  a=[x for x in base if x['escenario']==case and x['metodo']==met and x['remuestreo']=='sistematico' and x['umbral']=='0.5' and x['segmento']=='estable']
  b=[x for x in pfs if x['escenario']==case and x['metodo']==met and x['segmento']=='estable'];assert len(a)==len(b)==5
  av={k:float(np.mean([float(r[k]) for r in a])) for k in ('rmse','cobertura')};bv={k:float(np.mean([float(r[k]) for r in b])) for k in ('rmse','cobertura')}
  summary[met+'_'+case]={'original':av,'probabilistico':bv};pf_checks.append(bv['cobertura']>=av['cobertura']-.1);ag.append(av);bg.append(bv)
 pf_checks.extend([np.mean([x['rmse'] for x in bg])<=1.1*np.mean([x['rmse'] for x in ag]),np.mean([x['cobertura'] for x in bg])>=np.mean([x['cobertura'] for x in ag])-.05])
joint=kf_ok and all(pf_checks);assert kf_ok and not joint
files=['estimadores.py','estudio_remuestreo.py','gauss_remuestreo_avanzado.py','evaluar_remuestreo_gemelo.py','puerta_probabilistica_experimental.py','evaluar_puerta_probabilistica.py','evaluar_puerta_prob_pf.py','PROTOCOLO_REMUESTREO_AVANZADO.md']
manifest={'fecha_utc':datetime.now(timezone.utc).isoformat(),'baseline_git':'064404b','semillas_dev_gauss':list(range(3101,3121)),'semillas_dev_gemelo':list(range(501,506)),'semillas_independientes_pendientes':list(range(3201,3206)),'configuracion_oficial':'sistematico_ess_0.5_modo_original','pf_candidato':{'metodo':'estratificado','umbral':.75},'pf_elegible_adopcion':False,'puerta_prob_kf_criterios':[bool(x) for x in checks],'puerta_prob_kf_elegible':kf_ok,'puerta_prob_pf_criterios':[bool(x) for x in pf_checks],'puerta_prob_elegible_conjunta':joint,'informacion':'PF estratificado y puerta probabilistica se evaluan solo como exploratorios no elegibles para adopcion conjunta; baseline congelado','resumen_desarrollo':summary,'sha256':{f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in files}}
(P/'congelacion.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf-8')
print('KF probabilistico pasa por separado:',kf_ok,'pasa como modelo compartido:',joint,'PF exploratorio',exp['metodo'],exp['umbral'])
if not kf_ok or joint:raise RuntimeError('Decision no coincide con reglas predefinidas')
if __name__=='__main__':pass
