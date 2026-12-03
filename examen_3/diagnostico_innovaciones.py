"""Innovaciones, covarianza predicha y NIS usando solo observables y salidas."""
import json
import numpy as np
from campana import ROOT,OUT,ESCENARIOS,leer
from estimadores import H,Q,R,P0,discretizar


def Pmat(r):
    a,b,c,d,e,g=r[5:11]
    return np.array([[a,b,c],[b,d,e],[c,e,g]])


def main():
    resumen={}
    for grupo,seeds in [('desarrollo',range(101,106)),('prueba',range(201,206))]:
        resumen[grupo]={}
        for caso in ESCENARIOS:
            nis=[]; grados=[]; innovaciones=[]; Ppp=[]
            for seed in seeds:
                m=leer(ROOT/f'datos/{caso}_{seed}_mediciones.csv')
                with np.load(OUT/f'{caso}_{seed}_estimaciones.npz') as archivo:r=archivo['pf200']
                for k in range(len(m)):
                    validos=np.isfinite(r[k,11:14]);
                    if not validos.any():continue
                    if k==0: pred=P0
                    else:
                        prev=m[k-1]; d=int(prev['puerta_conocida']) if prev['puerta_conocida'] else 0
                        F,_=discretizar(d);pred=F@Pmat(r[k-1])@F.T+Q
                    h=H[validos];cov=h@pred@h.T+R[np.ix_(validos,validos)];inn=r[k,11:14][validos]
                    nis.append(float(inn@np.linalg.solve(cov,inn)));grados.append(int(validos.sum()))
                innovaciones.append(r[:,11:14]);Ppp.extend(r[:,8])
            a=np.concatenate(innovaciones);mask=np.isfinite(a[:-1])&np.isfinite(a[1:]);
            lag=[]
            # Se excluyen los límites entre trayectorias para no inventar continuidad.
            for canal in range(3):
                pares=[(r[:-1,canal],r[1:,canal]) for r in innovaciones]
                x=np.concatenate([v[0] for v in pares]);y=np.concatenate([v[1] for v in pares]);ok=np.isfinite(x)&np.isfinite(y)
                lag.append(float(np.corrcoef(x[ok],y[ok])[0,1]))
            resumen[grupo][caso]={'NIS_medio':float(np.mean(nis)),'grados_medio':float(np.mean(grados)),
                'innovacion_media_C':np.nanmean(a,axis=0).tolist(),'innovacion_std_C':np.nanstd(a,axis=0).tolist(),
                'innovacion_correlacion_lag1':lag,'Ppp_medio_C2':float(np.mean(Ppp))}
    with (OUT/'innovaciones.json').open('w',encoding='utf-8') as f:json.dump(resumen,f,indent=2,ensure_ascii=False,allow_nan=False)
    print(json.dumps(resumen,indent=2,ensure_ascii=False))


if __name__=='__main__':main()
