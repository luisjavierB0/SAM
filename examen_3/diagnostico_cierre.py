"""Diagnóstico descriptivo con semillas de desarrollo; verdad solo para evaluación."""
import json
from pathlib import Path
import numpy as np
from campana import ROOT,leer
from estimadores import Q,R,discretizar


def main():
    resultados={}; residuos=[]; por_trayectoria=[]; w_nom=[]; w_oculto=[]
    for seed in range(101,106):
        m=leer(ROOT/f'datos/nominal_{seed}_mediciones.csv');v=leer(ROOT/f'datos/nominal_{seed}_verdad.csv')
        x=np.array([[float(z[k]) for k in ('T_aire_C','T_producto_C','T_pared_C')] for z in v])
        z=np.array([[float(z[k]) for k in ('T_RTD_C','T_NTC_C','T_pared_C')] for z in m]);e=z-x[:,[0,0,2]]
        residuos.append(e);por_trayectoria.append(e.mean(axis=0))
        for modo,lista in [('nominal',w_nom),('oculto',w_oculto)]:
            w=[]
            for k in range(1,len(m)):
                prev=m[k-1];d=int(prev['puerta_conocida']) if modo=='nominal' else 0
                F,B=discretizar(d);u=np.array([float(prev['q_frio_W']),float(prev['T_amb_C'])]);w.append(x[k]-F@x[k-1]-B@u)
            lista.append(np.array(w))
    r=np.concatenate(residuos);medias=np.array(por_trayectoria);centrado=np.concatenate([x-x.mean(axis=0) for x in residuos]);
    resultados['R_supuesta_C2']=R.tolist();resultados['medicion']={'media_por_trayectoria_C':medias.tolist(),
      'covarianza_global_C2':np.cov(r,rowvar=False).tolist(),'covarianza_centrada_trayectoria_C2':np.cov(centrado,rowvar=False).tolist(),
      'correlacion_lag1_por_canal':[float(np.corrcoef(np.concatenate([z[:-1,j] for z in residuos]),np.concatenate([z[1:,j] for z in residuos]))[0,1]) for j in range(3)]}
    resultados['Q_supuesta_C2_por_10s']=Q.tolist()
    for nombre,lista in [('puerta_conocida',w_nom),('puerta_oculta',w_oculto)]:
        a=np.concatenate(lista);resultados[nombre]={'media_C_por_10s':a.mean(axis=0).tolist(),'std_C_por_10s':a.std(axis=0).tolist(),
         'lag1':[float(np.corrcoef(np.concatenate([z[:-1,j] for z in lista]),np.concatenate([z[1:,j] for z in lista]))[0,1]) for j in range(3)]}
    out=ROOT/'resultados'/'cierre';out.mkdir(exist_ok=True)
    (out/'diagnostico_desarrollo.json').write_text(json.dumps(resultados,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(resultados,indent=2,ensure_ascii=False))


if __name__=='__main__':main()
