import csv
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent/'resultados/robusto'
with (P/'resumen_por_escenario.csv').open(encoding='utf8',newline='') as f:rows=list(csv.DictReader(f))
cases=('nominal','puerta_oculta','perdida','falla');methods=('KF','PF-200','PF-1000');modes=('posterior','fijo','robusto');colors=('#555555','#0072B2','#D55E00');fig,axes=plt.subplots(2,4,figsize=(14,7),sharey='row',constrained_layout=True)
for col,case in enumerate(cases):
 for j,mode in enumerate(modes):
  data=[next(r for r in rows if r['escenario']==case and r['metodo']==m and r['segmento']=='estable' and r['estrategia']==mode) for m in methods];x=np.arange(3)+(j-1)*.22;coverage=[100*float(a['cobertura_media']) for a in data];lo=[100*(float(a['cobertura_media'])-float(a['cobertura_ic95_inferior'])) for a in data];hi=[100*(float(a['cobertura_ic95_superior'])-float(a['cobertura_media'])) for a in data];width=[float(a['ancho_medio_media']) for a in data];maximum=[float(a['ancho_maximo']) for a in data]
  axes[0,col].errorbar(x,coverage,yerr=[lo,hi],fmt='o',color=colors[j],markersize=4,capsize=2,label=mode);axes[1,col].scatter(x,width,color=colors[j],s=24);axes[1,col].vlines(x,width,maximum,color=colors[j],alpha=.7);axes[1,col].scatter(x,maximum,color=colors[j],marker='_',s=30)
 axes[0,col].axhline(95,ls='--',color='gray');axes[1,col].axhline(2,ls=':',color='red');axes[0,col].set_title(case.replace('_',' ').capitalize())
 for ax in axes[:,col]:ax.set_xticks(range(3),methods,rotation=25);ax.grid(axis='y',alpha=.25)
axes[0,0].set_ylabel('Cobertura media (%) e IC bootstrap');axes[1,0].set_ylabel('Ancho estable medio—máximo (°C)');h,l=axes[0,0].get_legend_handles_labels();fig.legend(h,l,loc='lower center',ncol=3,bbox_to_anchor=(.5,-.03));fig.suptitle('Calibración robusta: 40 trayectorias por escenario');fig.savefig(P/'cobertura_ancho_robusto.png',dpi=160,bbox_inches='tight');plt.close(fig)
