"""Evaluación posterior de estimaciones contra la verdad simulada."""
import csv
import json
import time
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent


def leer(p):
    with p.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))


def main():
    resumen={}
    for escenario in ('nominal','perdida'):
        estim=leer(ROOT/f'resultados/{escenario}_101_estimaciones.csv')
        verdad=leer(ROOT/f'datos/{escenario}_101_verdad.csv')
        assert len(estim)==len(verdad)==4321
        assert all(float(a['t_s'])==float(b['t_s']) for a,b in zip(estim,verdad))
        tp=np.array([float(x['T_producto_C']) for x in verdad]);t=np.array([float(x['t_s']) for x in verdad])/3600
        kf=np.array([float(x['kf_producto_C']) for x in estim]);pf=np.array([float(x['pf_producto_C']) for x in estim])
        sigma=np.sqrt(np.array([float(x['P_pp']) for x in estim]));p025=np.array([float(x['pf_p025_C']) for x in estim]);p975=np.array([float(x['pf_p975_C']) for x in estim])
        resumen[escenario]={}
        for nombre,y,lo,hi in [('KF',kf,kf-1.96*sigma,kf+1.96*sigma),('PF200',pf,p025,p975)]:
            e=y-tp
            resumen[escenario][nombre]={'rmse_C':float(np.sqrt(np.mean(e*e))),'sesgo_C':float(e.mean()),
                'cobertura_95':float(((lo<=tp)&(tp<=hi)).mean()),'ancho_medio_C':float((hi-lo).mean())}
        fig,ax=plt.subplots(figsize=(10,4),constrained_layout=True)
        ax.plot(t,tp,label='Tp verdadera (evaluación)',lw=1.5);ax.plot(t,kf,label='Kalman',lw=.9);ax.plot(t,pf,label='Partículas 200',lw=.8)
        if escenario=='perdida':ax.axvspan(6,6+1/6,color='gray',alpha=.25,label='Sin mediciones')
        ax.set_xlabel('Tiempo (h)');ax.set_ylabel('Temperatura del producto (°C)');ax.grid(alpha=.3);ax.legend()
        fig.savefig(ROOT/f'resultados/{escenario}_101_comparacion.png',dpi=150);plt.close(fig)
    with (ROOT/'resultados/metricas_101.json').open('w',encoding='utf-8') as f:json.dump(resumen,f,indent=2,ensure_ascii=False)
    print(json.dumps(resumen,indent=2,ensure_ascii=False))


if __name__=='__main__':main()
