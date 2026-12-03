"""Diagnóstico de proceso con KF únicamente en 101–105; no altera el filtro final."""
import csv
import json
import time
from pathlib import Path
import numpy as np
from estimadores import H,Q,R,X0,P0,discretizar,VAR_AIRE_OCULTO
from campana import ROOT,leer,estable

OUT=ROOT/'resultados'/'optimizacion';OUT.mkdir(exist_ok=True)
PI_PUERTA=55/(7200+55)
SIGMA_AIRE_OCULTO=np.sqrt(VAR_AIRE_OCULTO)
CANDIDATOS=('original','media_puerta','q_residual','media_y_q')


def kf(datos,candidato):
    x=X0.copy();P=P0.copy();sal=[]; t0=time.perf_counter()
    for k,fila in enumerate(datos):
        if k:
            prev=datos[k-1];oculta=prev['puerta_conocida']==''
            modo=(PI_PUERTA if candidato in ('media_puerta','media_y_q') else 0.) if oculta else int(prev['puerta_conocida'])
            F,B=discretizar(modo);u=np.array([float(prev['q_frio_W']),float(prev['T_amb_C'])])
            proceso=Q.copy()
            if oculta and candidato in ('q_residual','media_y_q'):proceso[0,0]=SIGMA_AIRE_OCULTO**2
            x=F@x+B@u;P=F@P@F.T+proceso
        z=np.array([float(fila[c]) if fila[c]!='' else np.nan for c in ('T_RTD_C','T_NTC_C','T_pared_C')]);ok=np.isfinite(z);nis=np.nan
        if ok.any():
            h=H[ok];r=R[np.ix_(ok,ok)];e=z[ok]-h@x;S=h@P@h.T+r;nis=float(e@np.linalg.solve(S,e))
            K=np.linalg.solve(S,h@P).T;x=x+K@e;I=np.eye(3)-K@h;P=I@P@I.T+K@r@K.T;P=(P+P.T)/2
        sal.append([*x,*P[np.triu_indices(3)],nis])
    return np.array(sal),time.perf_counter()-t0


def main():
    filas=[]
    for seed in range(101,106):
        for caso in ('nominal','puerta_oculta','perdida','falla'):
            datos=leer(ROOT/f'datos/{caso}_{seed}_mediciones.csv')
            ejecuciones={c:kf(datos,c) for c in CANDIDATOS}
            # Solo después de completar los ajustes se lee la verdad para evaluación.
            with np.load(ROOT/f'resultados/cierre/{caso}_{seed}_estimaciones.npz') as archivo:anterior=archivo['pf200']
            assert np.allclose(ejecuciones['original'][0][:,:9],anterior[:,2:11],atol=1e-10)
            verdad=leer(ROOT/f'datos/{caso}_{seed}_verdad.csv');tp=np.array([float(z['T_producto_C']) for z in verdad]);t=np.array([float(z['t_s']) for z in verdad])
            with (ROOT/f'datos/{caso}_{seed}_parametros_verdad.json').open(encoding='utf-8') as f:eventos=json.load(f)['eventos_puerta']
            est=estable(t,eventos)
            for c,(r,seg) in ejecuciones.items():
                err=r[:,1]-tp;half=1.96*np.sqrt(r[:,6]);ancho=2*half;coverage=np.abs(err)<=half
                filas.append({'semilla':seed,'escenario':caso,'candidato':c,'rmse_C':float(np.sqrt(np.mean(err**2))),
                    'sesgo_C':float(err.mean()),'ancho95_C':float(ancho.mean()),'cobertura':float(coverage.mean()),
                    'cobertura_estable':float(coverage[est].mean()),'ancho_estable_C':float(ancho[est].mean()),
                    'nis_medio':float(np.nanmean(r[:,9])),'tiempo_us_muestra':seg/len(datos)*1e6})
            print(seed,caso,'terminado',flush=True)
    with (OUT/'diagnostico_kf_candidatos.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=filas[0]);w.writeheader();w.writerows(filas)
    print('p puerta=',PI_PUERTA,'Q aire oculto=',SIGMA_AIRE_OCULTO**2,flush=True)


if __name__=='__main__':main()
