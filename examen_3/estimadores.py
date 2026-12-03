"""Kalman lineal y partículas bootstrap; solo leen mediciones observables."""
import argparse
import csv
import math
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.linalg import expm
from scipy.special import logsumexp

X0=np.array([-25.,-25.,-20.45]); P0_ANTERIOR=np.diag([1.,1.,1.]); P0=np.diag([.01,.01,.01])
Q=np.diag(np.array([.05,.005,.01])**2)
R=np.diag(np.array([.153,.353,.266])**2)
PROB_PUERTA=55/(7200+55)
VAR_PUERTA=.0063613184687512465  # Varianza de la contribución de puerta en desarrollo.
VAR_AIRE_OCULTO=Q[0,0]+VAR_PUERTA
H=np.array([[1.,0,0],[1.,0,0],[0,0,1.]])


@lru_cache(maxsize=None)
def discretizar(puerta, dt=10.):
    ca,cp,cw=6000.,60000.,30000.;gaw,gap,gwe,gs,gd=8.,3.,.8,.15,12.
    g=gs+gd*puerta
    A=np.array([[-(gaw+gap+g)/ca,gap/ca,gaw/ca],[gap/cp,-gap/cp,0],[gaw/cw,0,-(gwe+gaw)/cw]])
    B=np.array([[-1/ca,g/ca],[0,0],[0,gwe/cw]])
    bloque=np.zeros((5,5));bloque[:3,:3]=A;bloque[:3,3:]=B
    M=expm(bloque*dt)
    return M[:3,:3],M[:3,3:]


def percentiles(valores,pesos):
    orden=np.argsort(valores);v=valores[orden];w=np.cumsum(pesos[orden]);w[-1]=1.
    # Inversa de la CDF empírica ponderada; no interpolar masa entre partículas.
    return v[np.searchsorted(w,[.025,.975],side='left')]


def remuestrear(pesos,rng):
    n=len(pesos);pos=(rng.random()+np.arange(n))/n
    acumulado=np.cumsum(pesos);acumulado[-1]=1.
    return np.searchsorted(acumulado,pos,side='right')


def filtrar(mediciones,n=200,semilla=900101,tiempos=None,diagnosticos=None,modelo='original'):
    if n<2: raise ValueError('Se requieren al menos dos partículas')
    if modelo not in ('original','media_puerta','q_residual','media_y_q'): raise ValueError('Modelo no reconocido')
    rng=np.random.default_rng(semilla);x=X0.copy();P=P0.copy()
    particulas=rng.multivariate_normal(X0,P0,n);pesos=np.full(n,1/n);salida=[]
    ancestros=np.arange(n) if diagnosticos is not None else None
    for k,fila in enumerate(mediciones):
        t0=time.perf_counter_ns()
        if k:
            anterior=mediciones[k-1]; dt=float(fila['t_s'])-float(anterior['t_s'])
            if dt != 10: raise ValueError('Se esperan muestras cada 10 s')
            oculta=anterior['puerta_conocida']==''
            puerta=(PROB_PUERTA if modelo in ('media_puerta','media_y_q') else 0.) if oculta else int(anterior['puerta_conocida'])
            F,B=discretizar(puerta,dt);u=np.array([float(anterior['q_frio_W']),float(anterior['T_amb_C'])])
            proceso=Q.copy()
            if oculta and modelo in ('q_residual','media_y_q'): proceso[0,0]=VAR_AIRE_OCULTO
            x=F@x+B@u;P=F@P@F.T+proceso
            if tiempos is not None: tiempos['kf_ns']+=time.perf_counter_ns()-t0
            t0=time.perf_counter_ns()
            particulas=particulas@F.T+B@u+rng.multivariate_normal(np.zeros(3),proceso,n)
            if tiempos is not None: tiempos['pf_ns']+=time.perf_counter_ns()-t0
        z=np.array([float(fila[c]) if fila[c]!='' else np.nan for c in ('T_RTD_C','T_NTC_C','T_pared_C')])
        disponibles=np.isfinite(z);innov=np.full(3,np.nan);remuestreo=False
        t0=time.perf_counter_ns()
        if disponibles.any():
            h=H[disponibles];r=R[np.ix_(disponibles,disponibles)];e=z[disponibles]-h@x;innov[disponibles]=e
            S=h@P@h.T+r;K=np.linalg.solve(S,h@P).T
            x=x+K@e; I=np.eye(3)-K@h;P=I@P@I.T+K@r@K.T;P=(P+P.T)/2
            if tiempos is not None: tiempos['kf_ns']+=time.perf_counter_ns()-t0
            t0=time.perf_counter_ns()
            error=z[disponibles]-particulas@h.T
            logprev=np.full(n,-np.inf); np.log(pesos,out=logprev,where=pesos>0)
            logw=logprev-.5*np.sum(error**2/np.diag(r),axis=1)
            normalizador=logsumexp(logw)
            if not np.isfinite(normalizador): raise FloatingPointError('Todas las verosimilitudes son inválidas')
            pesos=np.exp(logw-normalizador)
        neff=1/np.sum(pesos**2);media=np.sum(particulas*pesos[:,None],axis=0)
        bajo,alto=percentiles(particulas[:,1],pesos)
        suma=pesos.sum()
        if diagnosticos is not None:
            diagnosticos.append({'var_tp':float(np.dot(pesos,(particulas[:,1]-media[1])**2)),
                                'ancestros_antes':int(np.unique(ancestros).size),'neff':float(neff)})
        if disponibles.any() and neff<n/2:
            indices=remuestrear(pesos,rng)
            particulas=particulas[indices]
            if diagnosticos is not None: ancestros=ancestros[indices]
            pesos.fill(1/n);remuestreo=True
        if diagnosticos is not None: diagnosticos[-1]['ancestros_despues']=int(np.unique(ancestros).size)
        if tiempos is not None: tiempos['pf_ns']+=time.perf_counter_ns()-t0
        salida.append([float(fila['t_s']),int(disponibles.sum()),*x,*P[np.triu_indices(3)],*innov,
                       *media,bajo,alto,neff,suma,int(remuestreo)])
    return np.asarray(salida)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('mediciones',type=Path);parser.add_argument('--particulas',type=int,default=200)
    parser.add_argument('--seed',type=int,default=900101);parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--modelo',choices=['original','media_puerta','q_residual','media_y_q'],default='original');a=parser.parse_args()
    with a.mediciones.open(newline='',encoding='utf-8') as f: datos=list(csv.DictReader(f))
    salida=filtrar(datos,a.particulas,a.seed,modelo=a.modelo)
    campos=['t_s','canales','kf_aire_C','kf_producto_C','kf_pared_C','P_aa','P_ap','P_aw','P_pp','P_pw','P_ww',
            'innov_rtd','innov_ntc','innov_pared','pf_aire_C','pf_producto_C','pf_pared_C','pf_p025_C','pf_p975_C','neff','suma_pesos','remuestreo']
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(campos);w.writerows(salida)
    print('Estimaciones:',a.out,'muestras:',len(salida),'remuestreos:',int(salida[:,-1].sum()))


if __name__=='__main__':main()
