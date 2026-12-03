"""Una figura de cobertura y ancho en operación estable para ambas versiones."""
import csv
import matplotlib.pyplot as plt
import numpy as np
from evaluar_optimizacion import OUT


def main():
    with (OUT/'tabla_final.csv').open(newline='',encoding='utf-8') as f:r=list(csv.DictReader(f))
    casos=('nominal','puerta_oculta','perdida','falla');etiquetas=('Nominal','Puerta oculta','Pérdida','Falla')
    fig,ejes=plt.subplots(1,2,figsize=(11,4.5),constrained_layout=True);x=np.arange(4)
    for metodo,color in [('KF','tab:blue'),('PF200','tab:orange'),('PF1000','tab:green')]:
        for modelo,estilo in [('original','--'),('media_y_q','-')]:
            datos=[next(z for z in r if z['escenario']==c and z['metodo']==metodo and z['modelo']==modelo and z['segmento']=='estable') for c in casos]
            etiqueta=metodo+(' original' if modelo=='original' else ' candidato')
            ejes[0].plot(x,[100*float(z['cobertura_media']) for z in datos],estilo,marker='o',color=color,label=etiqueta)
            ejes[1].plot(x,[float(z['ancho95_C_media']) for z in datos],estilo,marker='o',color=color,label=etiqueta)
    ejes[0].axhline(95,color='black',ls=':',label='Nominal 95 %');ejes[1].axhline(2,color='black',ls=':',label='Máximo 2 °C')
    ejes[0].set_ylabel('Cobertura media por trayectoria (%)');ejes[1].set_ylabel('Ancho medio del intervalo (°C)')
    for ax in ejes:ax.set_xticks(x,etiquetas,rotation=15);ax.grid(alpha=.25)
    ejes[0].set_ylim(0,105);ejes[1].set_ylim(0,2.1);ejes[0].legend(fontsize=7,ncol=2,loc='lower left')
    fig.suptitle('401–405 · Puerta cerrada al menos 10 min')
    fig.savefig(OUT/'cobertura_ancho_final.png',dpi=160);plt.close(fig)


if __name__=='__main__':main()
