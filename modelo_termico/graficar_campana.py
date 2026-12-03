"""Figuras compactas para la campaña de examen 2."""
import csv
import json
import matplotlib.pyplot as plt
from campana import SALIDA, NOMBRES


def main():
    with (SALIDA/'convergencia.csv').open(newline='',encoding='utf-8') as f: conv=list(csv.DictReader(f))
    with (SALIDA/'metricas.json').open(encoding='utf-8') as f: metricas=json.load(f)
    fig, axes=plt.subplots(1,2,figsize=(11,4.5),constrained_layout=True)
    etiquetas=['Nominal','Sello ×2','Falla','Mejora NTC']
    p95=[float(next(x['max_tp_p95_C'] for x in conv if x['escenario']==n and x['n']=='800')) for n in NOMBRES]
    axes[0].scatter(range(4),p95,color=['steelblue','steelblue','tomato','seagreen'],s=55)
    axes[0].set_xticks(range(4),etiquetas)
    axes[0].axhline(-15,color='red',linestyle='--',label='Límite superior de conservación')
    axes[0].set_ylim(-27,-12);axes[0].set_ylabel('Percentil 95 de máxima Tp (°C)');axes[0].legend(fontsize=8)
    x=list(range(4));anchos=[metricas[n]['NTC_estable']['ancho_95_C'] for n in NOMBRES]
    axes[1].bar(x,anchos,color=['steelblue','steelblue','tomato','seagreen'])
    axes[1].set_xticks(x,etiquetas);axes[1].axhline(2,color='red',linestyle='--',label='Meta de ancho')
    axes[1].set_ylabel('Ancho de intervalo NTC en aire (°C)');axes[1].legend(fontsize=8)
    for a in axes:a.grid(axis='y',alpha=.25)
    fig.savefig(SALIDA/'comparacion_escenarios.png',dpi=150);plt.close(fig)


if __name__=='__main__': main()
