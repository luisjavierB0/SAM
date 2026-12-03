"""Diagnóstico genealógico PF en un sistema gaussiano conocido de 4321 muestras."""
import csv
import json
import time
from pathlib import Path
import numpy as np
from consistencia import crear
from estimadores import filtrar

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'resultados'/'optimizacion';OUT.mkdir(exist_ok=True)


def main():
    filas=[];puntos=[]
    for seed in range(101,106):
        datos,verdad=crear(seed,4321)
        for n in ((200,1000,5000) if seed==101 else (200,1000)):
            registro=[];inicio=time.perf_counter();r=filtrar(datos,n=n,semilla=5000+seed,diagnosticos=registro);seg=time.perf_counter()-inicio
            var=np.array([x['var_tp'] for x in registro]);anc=np.array([x['ancestros_despues'] for x in registro]);P=r[:,8]
            tp=verdad[:,1]; c=((r[:,17]<=tp)&(tp<=r[:,18]))
            filas.append({'semilla':seed,'particulas':n,'var_pf_media_C2':float(var.mean()),'var_kf_media_C2':float(P.mean()),
               'razon_var_media':float(np.mean(var/P)),'ancestros_final':int(anc[-1]),'ancestros_min':int(anc.min()),
               'neff_medio':float(r[:,19].mean()),'remuestreos':int(r[:,-1].sum()),
               'cobertura_pf':float(c.mean()),'cobertura_kf':float((np.abs(r[:,3]-tp)<=1.96*np.sqrt(P)).mean()),
               'rmse_diferencia_pf_kf':float(np.sqrt(np.mean((r[:,15]-r[:,3])**2))),'tiempo_s':seg})
            for k in (0,60,600,2160,4320):
                puntos.append({'semilla':seed,'particulas':n,'t_s':k*10,'var_pf_C2':var[k],
                               'var_kf_C2':P[k],'neff':r[k,19],'ancestros':anc[k]})
            print('Gaussiano 4321:',seed,n,'var PF/KF',filas[-1]['razon_var_media'],'ancestros',anc[-1],flush=True)
    for nombre,datos in [('diversidad_resumen.csv',filas),('diversidad_puntos.csv',puntos)]:
        with (OUT/nombre).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=datos[0]);w.writeheader();w.writerows(datos)


if __name__=='__main__':main()
