"""Ensayo independiente lineal gaussiano: generador con Q, R y puerta conocidos."""
import json
import time
from pathlib import Path
import numpy as np
from estimadores import X0,P0,Q,R,H,discretizar,filtrar

ROOT=Path(__file__).resolve().parent


def crear(semilla, n=600):
    rng=np.random.default_rng(semilla); x=rng.multivariate_normal(X0,P0)
    filas=[]; verdad=[]
    for k in range(n):
        if k:
            prev=filas[-1];F,B=discretizar(int(prev['puerta_conocida']))
            x=F@x+B@np.array([float(prev['q_frio_W']),25.])+rng.multivariate_normal(np.zeros(3),Q)
        z=H@x+rng.multivariate_normal(np.zeros(3),R)
        puerta=int((k//90)%2==1)
        filas.append({'t_s':str(k*10),'q_frio_W':str(250 if k%100<50 else 0),'T_amb_C':'25',
                      'T_RTD_C':str(z[0]),'T_NTC_C':str(z[1]),'T_pared_C':str(z[2]),'puerta_conocida':str(puerta)})
        verdad.append(x.copy())
    return filas,np.array(verdad)


def main(destino=None):
    resultados={};muestras={200:[],1000:[],5000:[]}
    for seed in range(50,56):
        datos,verdad=crear(seed)
        for n in muestras:
            resultado=filtrar(datos,n,seed+5000)
            sigma=np.sqrt(resultado[:,8]);kf=resultado[:,3];pf=resultado[:,15]
            muestras[n].append({'z_rms':float(np.sqrt(np.mean(((pf-kf)/sigma)**2))),
                'rmse_diferencia':float(np.sqrt(np.mean((pf-kf)**2))),
                'razon_ancho':float(np.mean((resultado[:,18]-resultado[:,17])/(3.92*sigma))),
                'kf_cobertura':float(np.mean(np.abs(kf-verdad[:,1])<=1.96*sigma)),
                'pf_cobertura':float(np.mean((resultado[:,17]<=verdad[:,1])&(verdad[:,1]<=resultado[:,18]))),
                'neff_medio':float(np.mean(resultado[:,19])),'remuestreos':int(resultado[:,-1].sum())})
        print('Consistencia: trayectoria',seed,flush=True)
    for n,filas in muestras.items():
        resultados[str(n)]={k:float(np.mean([x[k] for x in filas])) for k in filas[0]}
        resultados[str(n)]['trayectorias']=filas
    out=Path(destino) if destino is not None else ROOT/'resultados'/'consistencia_gaussiana.json'
    with out.open('w',encoding='utf-8') as f:json.dump(resultados,f,ensure_ascii=False,indent=2)
    print(json.dumps({k:{a:b for a,b in v.items() if a!='trayectorias'} for k,v in resultados.items()},indent=2),flush=True)


if __name__=='__main__':main()
