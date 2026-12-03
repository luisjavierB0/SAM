"""Coberturas por escenario y condición de puerta en evaluación independiente."""
import json
import numpy as np
import matplotlib.pyplot as plt
from cierre_independiente import OUT


def main():
    datos=json.loads((OUT/'resumen_final.json').read_text(encoding='utf-8'))
    casos=('nominal','puerta_oculta','perdida','falla');metodos=('KF','PF200','PF1000')
    fig,ejes=plt.subplots(1,2,figsize=(10,4.5),constrained_layout=True)
    for ax,segmento,titulo in zip(ejes,('estable_puerta','puerta_no_estable'),('Puerta cerrada ≥ 10 min','Puerta no estable')):
        matriz=np.array([[100*next(x['cobertura95_media'] for x in datos if x['escenario']==c and x['metodo']==m and x['segmento']==segmento) for c in casos] for m in metodos])
        img=ax.imshow(matriz,vmin=0,vmax=100,cmap='viridis',aspect='auto')
        for i in range(3):
            for j in range(4):ax.text(j,i,f'{matriz[i,j]:.1f}%',ha='center',va='center',color='white' if matriz[i,j]<55 else 'black')
        ax.set_xticks(range(4),('Nominal','Puerta\noculta','Pérdida','Falla'));ax.set_yticks(range(3),metodos);ax.set_title(titulo)
    fig.colorbar(img,ax=ejes,label='Cobertura media por trayectoria (%)');fig.suptitle('Evaluación independiente 301–305: cobertura no validada')
    fig.savefig(OUT/'cobertura_independiente.png',dpi=160);plt.close(fig)


if __name__=='__main__':main()
