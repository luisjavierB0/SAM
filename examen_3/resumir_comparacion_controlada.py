"""Agrega exclusivamente metricas de trayectorias independientes."""
import csv,json
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent/'resultados'/'comparacion_controlada'
SEEDS=range(1701,1706)
COND=('A_referencia','B_fijo_puerta','B_fijo_modo_oficial','C_sesgos','E_parametros','D_completo')

def read(p):
 with p.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
def write(path,rows):
 fields=list(dict.fromkeys(k for row in rows for k in row))
 with path.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def main():
 rows=[];gauss=[]
 for seed in SEEDS:
  p=P/f'parte_{seed}';a=read(p/'detalle.csv');g=read(p/'control_gaussiano.csv')
  assert len(a)==144 and len(g)==3 and all(int(x['semilla'])==seed for x in a+g)
  rows.extend(a)
  gauss.extend(g)
 write(P/'detalle.csv',rows);write(P/'control_gaussiano.csv',gauss)
 configs=[json.loads((P/f'parte_{seed}'/'configuracion.json').read_text(encoding='utf-8')) for seed in SEEDS]
 assert all(x['hash_estimadores']==configs[0]['hash_estimadores'] and x['P0']==configs[0]['P0'] and x['Q']==configs[0]['Q'] and x['R']==configs[0]['R'] for x in configs)
 config=configs[0];config['semillas']=list(SEEDS);config['nota']='Referencia y gemelo comparten parametros termicos y ambiente para igual semilla; difieren puerta, sensores, integracion y control.'
 (P/'configuracion.json').write_text(json.dumps(config,indent=2,ensure_ascii=False),encoding='utf-8')
 groups=defaultdict(list)
 for r in rows:groups[(r['escenario'],r['condicion'],r['metodo'],r['segmento'])].append(r)
 cols=('rmse','sesgo','cobertura','ancho','varianza','nis_global','innov_rtd_media_global','innov_rtd_lag1_global','neff_medio','frecuencia_remuestreo','tiempo_us_muestra')
 summary=[]
 for key,vals in groups.items():
  assert len(vals)==5
  row=dict(zip(('escenario','condicion','metodo','segmento'),key));row['trayectorias']=len(vals)
  for col in cols:
   x=np.array([float(v[col]) for v in vals if v[col]!=''])
   if len(x):
    for suffix,num in [('media',x.mean()),('sd',x.std(ddof=1)),('min',x.min()),('max',x.max())]:row[col+'_'+suffix]=float(num)
  summary.append(row)
 write(P/'tabla_comparativa.csv',summary)
 paired=[]
 for caso in ('nominal','puerta_oculta','perdida','falla'):
  for method in ('KF','PF200','PF1000'):
   for seg in ('global','estable'):
    for base,test,label in [('B_fijo_modo_oficial','C_sesgos','sesgos'),('C_sesgos','E_parametros','parametros'),('B_fijo_puerta','B_fijo_modo_oficial','puerta_oculta')]:
     row=dict(escenario=caso,metodo=method,segmento=seg,contraste=label,n=5)
     for col in ('rmse','sesgo','cobertura','ancho','varianza'):
      delta=[]
      for seed in SEEDS:
       def pick(cond):return next(z for z in rows if z['escenario']==caso and z['metodo']==method and z['segmento']==seg and z['condicion']==cond and int(z['semilla'])==seed)
       delta.append(float(pick(test)[col])-float(pick(base)[col]))
      row[col+'_delta_media']=float(np.mean(delta));row[col+'_delta_sd']=float(np.std(delta,ddof=1))
     paired.append(row)
 write(P/'contrastes_emparejados.csv',paired)
 fig,axes=plt.subplots(1,2,figsize=(12,4.8),sharey=True,constrained_layout=True)
 names=['Referencia','Fijo conocida','Fijo modo oficial','Sesgos','Parámetros','Completo'];xs=np.arange(6);bar=.24
 for ax,case in zip(axes,('nominal','puerta_oculta')):
  for j,method in enumerate(('KF','PF200','PF1000')):
   data=[next(z for z in summary if z['escenario']==case and z['metodo']==method and z['condicion']==cond and z['segmento']=='global') for cond in COND]
   v=np.array([100*z['cobertura_media'] for z in data]);sd=np.array([100*z['cobertura_sd'] for z in data])
   ax.bar(xs+(j-1)*bar,v,bar,label=method);ax.errorbar(xs+(j-1)*bar,v,yerr=sd,fmt='none',ecolor='black',capsize=2,lw=.7)
  ax.axhline(95,color='black',ls='--',lw=.8);ax.set_title(case.replace('_',' '));ax.set_xticks(xs,names,rotation=35,ha='right');ax.set_ylim(0,155);ax.grid(axis='y',alpha=.2)
 axes[0].set_ylabel('Cobertura media (%) ± DE por trayectoria');axes[1].legend();fig.savefig(P/'cobertura_comparada.png',dpi=160);plt.close(fig)
 print('Resultados:',len(rows),'filas;',len(summary),'grupos; control gaussiano:',len(gauss),'filas')
if __name__=='__main__':main()
