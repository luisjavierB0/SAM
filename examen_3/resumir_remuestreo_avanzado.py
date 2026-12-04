"""Agrega metricas por trayectoria y produce dos figuras comparativas."""
import csv,json
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent/'resultados'/'remuestreo_avanzado'
def read(p):
 with p.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
def write(p,rows):
 fields=list(dict.fromkeys(k for row in rows for k in row))
 with p.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def main():
 rows=[]
 for seed in range(3201,3206):
  a=read(P/f'independiente_gemelo_{seed}.csv');assert len(a)==60
  for x in a:
   if x['metodo']=='KF':continue
   cfg='baseline' if x['remuestreo']=='sistematico' and x['umbral']=='0.5' else 'estratificado_075_exploratorio'
   x['configuracion']=cfg;rows.append(x)
  k=read(P/f'puerta_prob_independiente_{seed}.csv')+read(P/f'puerta_prob_perturbada_independiente_{seed}.csv')
  for x in k:
   cfg='baseline' if x['modo']=='original' else 'puerta_prob_exploratoria'
   b=next(y for y in a if y['metodo']=='KF' and y['escenario']==x['escenario'] and y['segmento']==x['segmento'])
   if cfg=='baseline':
    for field in ('rmse','sesgo','cobertura','ancho'):
     assert abs(float(x[field])-float(b[field]))<1e-10
    x['varianza']=b['varianza']
   x.update(metodo='KF',configuracion=cfg,fallas=0,tiempo_us=x['costo_us']);rows.append(x)
  b=read(P/f'puerta_prob_pf_independiente_{seed}.csv');assert len(b)==24
  for x in b:x.update(configuracion='puerta_prob_exploratoria',tiempo_us=x['costo_us']);rows.append(x)
 assert len(rows)==480 and all(int(z['seed']) in range(3201,3206) for z in rows)
 write(P/'independiente_detalle.csv',rows)
 groups=defaultdict(list)
 for x in rows:groups[(x['escenario'],x['metodo'],x['configuracion'],x['segmento'])].append(x)
 cols=('rmse','sesgo','cobertura','ancho','ancho_max','varianza','nis','innov_lag1','neff','frecuencia','ancestros','ancestros_final','tiempo_us','brier','brier_climatologia');summary=[]
 for key,values in groups.items():
  assert len(values)==5
  row=dict(zip(('escenario','metodo','configuracion','segmento'),key));row['trayectorias']=5
  for col in cols:
   a=np.array([float(v[col]) for v in values if v.get(col,'') not in ('',None)])
   if len(a):
    for suf,value in [('media',a.mean()),('sd',a.std(ddof=1)),('min',a.min()),('max',a.max())]:row[col+'_'+suf]=float(value)
  summary.append(row)
 write(P/'independiente_resumen.csv',summary)
 g=read(P/'gauss_resumen.csv');methods=('sistematico','estratificado','residual','residual_estratificado');thresholds=(.25,.5,.75)
 fig,axes=plt.subplots(2,2,figsize=(12,7),constrained_layout=True)
 for col,n in enumerate((200,1000)):
  for row,metric in enumerate(('ratio_var','cobertura')):
   mat=np.array([[float(next(x for x in g if int(x['n'])==n and x['metodo']==m and float(x['umbral'])==thr)[metric+'_media']) for thr in thresholds] for m in methods])
   im=axes[row,col].imshow(mat,vmin=0,vmax=1,cmap='viridis',aspect='auto')
   for i in range(4):
    for j in range(3):axes[row,col].text(j,i,f'{mat[i,j]:.2f}',ha='center',va='center',color='white' if mat[i,j]<.55 else 'black',fontsize=9)
   axes[row,col].set_xticks(range(3),['0,25','0,50','0,75']);axes[row,col].set_yticks(range(4),['Sistemático','Estratificado','Residual','Residual estrat.']);axes[row,col].set_xlabel('Umbral Neff / N');axes[row,col].set_title(f'{"Varianza PF/KF" if metric=="ratio_var" else "Cobertura"}: N={n}')
 fig.colorbar(im,ax=axes,label='Media por trayectoria',shrink=.8);fig.savefig(P/'comparacion_remuestreo.png',dpi=160);plt.close(fig)
 fig,axes=plt.subplots(1,3,figsize=(12,4.2),sharey=True,constrained_layout=True);cases=['nominal','puerta_oculta','perdida','falla'];x=np.arange(4)
 for ax,met in zip(axes,('KF','PF200','PF1000')):
  configs=['baseline','puerta_prob_exploratoria'] if met=='KF' else ['baseline','estratificado_075_exploratorio','puerta_prob_exploratoria'];width=.75/len(configs)
  colors={'baseline':'#1f77b4','estratificado_075_exploratorio':'#ff7f0e','puerta_prob_exploratoria':'#2ca02c'}
  for j,cfg in enumerate(configs):
   z=[next(t for t in summary if t['escenario']==case and t['metodo']==met and t['configuracion']==cfg and t['segmento']=='estable') for case in cases];pos=x-.375+width/2+j*width
   ax.bar(pos,[100*a['cobertura_media'] for a in z],width,color=colors[cfg],label=cfg.replace('_exploratoria',' (exp.)').replace('_exploratorio',' (exp.)'))
   ax.errorbar(pos,[100*a['cobertura_media'] for a in z],yerr=[100*a['cobertura_sd'] for a in z],fmt='none',ecolor='black',lw=.6,capsize=2)
  ax.set_title(met);ax.axhline(95,color='black',ls='--',lw=.8);ax.set_xticks(x,['Nominal','Puerta\noculta','Pérdida','Falla']);ax.grid(axis='y',alpha=.15)
 axes[0].set_ylabel('Cobertura estable (%) ± DE por trayectoria');axes[-1].legend(fontsize=7);axes[0].set_ylim(0,155)
 fig.savefig(P/'cobertura_independiente.png',dpi=160);plt.close(fig)
 print('Detalle:',len(rows),'filas; resumen:',len(summary),'grupos')
if __name__=='__main__':main()
