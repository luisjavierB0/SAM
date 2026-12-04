import csv
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
P=Path(__file__).resolve().parent/'resultados/adaptativo'
with (P/'resumen_por_escenario.csv').open(encoding='utf8',newline='') as f:data=list(csv.DictReader(f))
cases=['nominal','puerta_oculta','perdida','falla'];methods=['KF','PF-200','PF-1000'];strategies=['posterior','fijo','niveles','normalizado'];colors=['#555555','#0072B2','#D55E00','#009E73'];fig,axs=plt.subplots(2,4,figsize=(15,7),sharey='row',constrained_layout=True)
for col,case in enumerate(cases):
 ax=axs[0,col];bx=axs[1,col]
 for j,st in enumerate(strategies):
  xs=np.arange(3)+(j-1.5)*.17;rs=[next(x for x in data if x['segmento']=='estable' and x['escenario']==case and x['metodo']==m and x['estrategia']==st) for m in methods];cov=[100*float(a['cobertura_media']) for a in rs];width=[float(a['ancho_medio_media']) for a in rs];maxw=[float(a['ancho_maximo_observado']) for a in rs]
  ax.scatter(xs,cov,s=35,color=colors[j],label=st,zorder=3);bx.scatter(xs,width,s=35,color=colors[j],zorder=3);bx.vlines(xs,width,maxw,color=colors[j],alpha=.6,lw=1);bx.scatter(xs,maxw,s=15,marker='_',color=colors[j])
 ax.axhline(95,color='gray',ls='--',lw=.8);bx.axhline(2,color='red',ls=':',lw=1);ax.set_title(case.replace('_',' ').capitalize());ax.set_ylim(30,103);bx.set_ylim(0,5.7)
 for a in (ax,bx):a.set_xticks(range(3),methods,rotation=25);a.grid(axis='y',alpha=.25)
axs[0,0].set_ylabel('Cobertura estable media (%)');axs[1,0].set_ylabel('Ancho estable (°C): media—máximo');handles,labels=axs[0,0].get_legend_handles_labels();fig.legend(handles,labels,loc='lower center',ncol=4,bbox_to_anchor=(.5,-.03));fig.suptitle('Intervalos E3: 30 trayectorias independientes por escenario');fig.savefig(P/'cobertura_ancho_estable.png',dpi=160,bbox_inches='tight');plt.close(fig)
