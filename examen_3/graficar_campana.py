"""Una figura compacta de cobertura y RMSE de prueba."""
import csv
import numpy as np
import matplotlib.pyplot as plt
from campana import OUT,ESCENARIOS


def main():
    with (OUT/'tabla_comparacion.csv').open(newline='',encoding='utf-8') as f: filas=list(csv.DictReader(f))
    metodos=('KF','PF200','PF1000');etiquetas=('Nominal','Puerta oculta','Pérdida','Falla');x=np.arange(4)
    fig,axes=plt.subplots(1,2,figsize=(10,4.2),constrained_layout=True)
    for j,metodo in enumerate(metodos):
        r=[next(v for v in filas if v['grupo']=='prueba' and v['escenario']==s and v['metodo']==metodo) for s in ESCENARIOS]
        axes[0].bar(x+(j-1)*.25,[float(v['rmse_C']) for v in r],width=.25,label=metodo)
        axes[1].bar(x+(j-1)*.25,[100*float(v['cobertura95']) for v in r],width=.25,label=metodo)
    axes[0].set_ylabel('RMSE de Tp (°C)');axes[1].set_ylabel('Cobertura empírica (%)')
    axes[1].axhline(95,color='black',linestyle='--',label='Referencia 95 %')
    for ax in axes:ax.set_xticks(x,etiquetas,rotation=15);ax.grid(axis='y',alpha=.25);ax.legend(fontsize=8)
    fig.suptitle('E3: cinco semillas de prueba; cobertura no validada')
    fig.savefig(OUT/'comparacion_prueba.png',dpi=160);plt.close(fig)


if __name__=='__main__':main()
