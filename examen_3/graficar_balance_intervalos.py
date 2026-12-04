"""Figuras de frontera y comparacion de intervalos, sin cambiar resultados."""
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent/'resultados'/'balance_intervalos'
def read(name):
 with (P/name).open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
def main():
 frontier=read('frontera_resumen.csv');summary=read('prueba_resumen.csv');cases=('nominal','puerta_oculta','perdida','falla');methods=('KF','PF200','PF1000');colors={'KF':'#1f77b4','PF200':'#d95f02','PF1000':'#278543'}
 fig,axes=plt.subplots(2,2,figsize=(10,7),sharex=True,sharey=True,constrained_layout=True)
 for ax,case in zip(axes.flat,cases):
  for method in methods:
   z=sorted([r for r in frontier if r['escenario']==case and r['metodo']==method and r['condicion']=='baseline'],key=lambda x:float(x['ancho']))
   ax.plot([float(r['ancho']) for r in z],[100*float(r['cobertura_media']) for r in z],label=method,color=colors[method])
  for y in (85,90,95):ax.axhline(y,color='gray',ls='--',lw=.6)
  ax.axvline(2,color='black',lw=.8);ax.set_title(case.replace('_',' '));ax.grid(alpha=.2)
 for ax in axes[-1]:ax.set_xlabel('Ancho total fijo simétrico (°C)')
 for ax in axes[:,0]:ax.set_ylabel('Cobertura estable media (%)')
 axes[0,0].legend();axes[0,0].set_ylim(0,105);fig.suptitle('Frontera descriptiva: baseline; medias por trayectoria');fig.savefig(P/'frontera_cobertura_ancho.png',dpi=160);plt.close(fig)
 fig,axes=plt.subplots(2,2,figsize=(10,7.4),sharex=False,sharey=True,constrained_layout=True);markers={'baseline':'o','fisico':'s','predictivo95':'^'}
 for ax,case in zip(axes.flat,cases):
  for method in methods:
   for cond in ('baseline','fisico','predictivo95'):
    x=next(z for z in summary if z['escenario']==case and z['metodo']==method and z['condicion']==cond and z['segmento']=='estable')
    cov=100*float(x['cobertura_media']);lo=100*float(x['cobertura_ic95_inferior']);hi=100*float(x['cobertura_ic95_superior'])
    ax.errorbar(float(x['ancho_medio_media']),cov,yerr=[[max(0,cov-lo)],[max(0,hi-cov)]],fmt=markers[cond],color=colors[method],capsize=2,lw=.6,markersize=5,label=method+' '+cond)
  ax.axhline(95,color='gray',ls='--',lw=.7);ax.axvline(2,color='black',ls=':',lw=.8);ax.set_title(case.replace('_',' '));ax.grid(alpha=.2)
 for ax in axes[-1]:ax.set_xlabel('Ancho medio estable (°C)')
 for ax in axes[:,0]:ax.set_ylabel('Cobertura estable (%) · IC bootstrap')
 handles,labels=axes[0,0].get_legend_handles_labels();fig.legend(handles,labels,loc='outside lower center',ncol=3,fontsize=8);fig.suptitle('Intervalos posteriores y predictivos; 20 trayectorias\nUn IC bootstrap degenerado no demuestra certeza',fontsize=11)
 fig.savefig(P/'comparacion_intervalos.png',dpi=160);plt.close(fig)
 print('Graficas guardadas')
if __name__=='__main__':main()
