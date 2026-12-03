"""Agregacion por trayectoria y graficas de convergencia y escenarios."""
import csv,glob,sys
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent/'resultados'/'convergencia_pf'
def read(path):
 with path.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
def write(path,rows):
 fields=list(dict.fromkeys(k for r in rows for k in r))
 with path.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def aggregate(rows,keys,cols):
 groups=defaultdict(list)
 for r in rows:groups[tuple(r[k] for k in keys)].append(r)
 output=[]
 for k,items in groups.items():
  row=dict(zip(keys,k));row['trayectorias']=len(items)
  for col in cols:
   a=np.array([float(z[col]) for z in items if z.get(col,'')!=''])
   if len(a):row[col+'_media']=float(a.mean());row[col+'_sd']=float(a.std(ddof=1)) if len(a)>1 else 0.;row[col+'_min']=float(a.min());row[col+'_max']=float(a.max())
  output.append(row)
 return output

def main():
 files=sorted(P.glob('gauss_21*.csv'));assert len(files)==20
 gauss=sum((read(f) for f in files),[]);write(P/'gauss_detalle.csv',gauss)
 base=[r for r in gauss if r['replica']=='0']
 cols=('rmse','sesgo','cobertura','ancho','var_pf','var_kf','razon_var','diferencia_media_kf','cobertura_kf','rmse_kf','neff','frecuencia_remuestreo','ancestros_medio','tiempo_us')
 gs=aggregate(base,('particulas','modo','segmento'),cols);write(P/'gauss_resumen.csv',gs)
 for phase in ('desarrollo','independiente'):
  paths=sorted(P.glob(f'{phase}_gemelo_*.csv'))
  if len(paths)!=5:continue
  rows=sum((read(f) for f in paths),[]);write(P/f'{phase}_detalle.csv',rows)
  cols2=('rmse','sesgo','cobertura','ancho','ancho_max','varianza','nis','innov_rtd','innov_lag1','neff','remuestreo','ancestros','tiempo_us')
  summary=aggregate(rows,('escenario','metodo','modo','segmento'),cols2);write(P/f'{phase}_resumen.csv',summary)
  if phase=='independiente':
   fig,ax=plt.subplots(figsize=(9,4.5),constrained_layout=True);cases=['nominal','puerta_oculta','perdida','falla'];pos=np.arange(4)
   for i,met in enumerate(('KF','PF200','PF1000')):
    vals=[next(r for r in summary if r['escenario']==c and r['metodo']==met and r['segmento']=='estable' and r['modo'] in ('baseline','original')) for c in cases]
    ax.bar(pos+(i-1)*.25,[100*x['cobertura_media'] for x in vals],.25,label=met)
    ax.errorbar(pos+(i-1)*.25,[100*x['cobertura_media'] for x in vals],yerr=[100*x['cobertura_sd'] for x in vals],fmt='none',ecolor='black',capsize=3,lw=.8)
   ax.axhline(95,color='black',ls='--');ax.set_ylim(0,160);ax.set_xticks(pos,cases);ax.set_ylabel('Cobertura estable (%) ± DE entre trayectorias');ax.legend();ax.grid(axis='y',alpha=.2);fig.savefig(P/'cobertura_gemelo.png',dpi=150);plt.close(fig)
 fig,axes=plt.subplots(1,2,figsize=(10,4),constrained_layout=True);nvals=[200,1000,5000,10000];pos=np.arange(4)
 for mode in ('original','orden_tp'):
  nused=nvals if mode=='original' else nvals[:2]
  v=[next(r for r in gs if int(r['particulas'])==n and r['modo']==mode and r['segmento']=='global') for n in nused]
  for ax,col in zip(axes,('razon_var','cobertura')):
   ax.errorbar(pos[:len(nused)],[r[col+'_media'] for r in v],yerr=[r[col+'_sd'] for r in v],marker='o',capsize=3,label=mode)
 axes[0].axhline(1,color='black',ls='--');axes[0].set_ylabel('Varianza media PF / KF')
 axes[1].axhline(.95,color='black',ls='--');axes[1].set_ylabel('Cobertura media por trayectoria')
 for ax in axes:ax.set_xticks(pos,['200\n(n=20)','1000\n(n=20)','5000\n(n=5)','10000\n(n=5)']);ax.set_xlabel('Partículas; n = trayectorias');ax.grid(alpha=.3);ax.legend()
 fig.suptitle('Control gaussiano: media ± DE entre trayectorias');fig.savefig(P/'convergencia_gaussiana.png',dpi=150);plt.close(fig)
 print('Resumenes y graficas actualizados')
if __name__=='__main__':main()
