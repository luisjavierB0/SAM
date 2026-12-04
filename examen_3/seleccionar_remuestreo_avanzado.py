"""Preselecciona usando solo 20 trayectorias gaussianas de desarrollo."""
import csv,json
from collections import defaultdict
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent/'resultados'/'remuestreo_avanzado'

def write(path,rows):
 fields=list(dict.fromkeys(k for z in rows for k in z))
 with path.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def main():
 rows=[]
 for seed in range(3101,3121):
  with (P/f'gauss_{seed}.csv').open(newline='',encoding='utf-8') as f:a=list(csv.DictReader(f))
  assert len(a)==(25 if seed<=3105 else 24) and all(int(z['semilla'])==seed for z in a);rows.extend(a)
 write(P/'gauss_detalle.csv',rows)
 groups=defaultdict(list)
 for z in rows:groups[(z['n'],z['metodo'],z['umbral'])].append(z)
 resumen=[];cols=('rmse','sesgo','cobertura','ancho','var_pf','var_kf','ratio_var','rms_pf_kf','rmse_kf','cobertura_kf','neff','frecuencia','ancestros_final','ancestros_medio','tiempo_us')
 for (n,method,threshold),items in groups.items():
  assert len(items)==(5 if n=='5000' else 20)
  r=dict(n=int(n),metodo=method,umbral=float(threshold),trayectorias=len(items))
  for col in cols:
   v=np.array([float(z[col]) for z in items]);r[col+'_media']=float(v.mean());r[col+'_sd']=float(v.std(ddof=1));r[col+'_min']=float(v.min());r[col+'_max']=float(v.max())
  resumen.append(r)
 write(P/'gauss_resumen.csv',resumen)
 def get(n,met,thr):return next(z for z in resumen if z['n']==n and z['metodo']==met and z['umbral']==thr)
 baseline={n:get(n,'sistematico',.5) for n in (200,1000)};ranking=[]
 for met in ('sistematico','estratificado','residual','residual_estratificado'):
  for thr in (.25,.5,.75):
   if met=='sistematico' and thr==.5:continue
   checks=[];score=0.
   for n in (200,1000):
    a=baseline[n];b=get(n,met,thr);den=max(abs(1-a['ratio_var_media']),1e-12)
    checks.extend([abs(1-b['ratio_var_media'])<=.95*den,b['rms_pf_kf_media']<=1.05*a['rms_pf_kf_media'],b['rmse_media']<=1.1*a['rmse_media'],b['cobertura_media']>=a['cobertura_media']-.05])
    score+=abs(1-b['ratio_var_media'])/den+b['rms_pf_kf_media']/a['rms_pf_kf_media']
   ranking.append(dict(metodo=met,umbral=thr,score=score,cumple=all(checks),condiciones=checks))
 ranking.sort(key=lambda x:x['score']);eligible=[x for x in ranking if x['cumple']];chosen=(eligible if eligible else ranking)[:2]
 out={'ranking':ranking,'preseleccion':chosen,'hay_candidato_elegible':bool(eligible),'criterio':'previamente escrito en PROTOCOLO_REMUESTREO_AVANZADO.md','semillas':list(range(3101,3121))}
 (P/'preseleccion.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8')
 print(json.dumps(out,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
