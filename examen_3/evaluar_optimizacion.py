"""Comparación emparejada de configuración original y candidata; verdad solo en evaluación."""
import argparse
import csv
import json
import time
from pathlib import Path
import numpy as np
from campana import ROOT,ESCENARIOS,leer,estable
from estimadores import P0,Q,R,H,PROB_PUERTA,VAR_AIRE_OCULTO,filtrar,discretizar

OUT=ROOT/'resultados'/'optimizacion';OUT.mkdir(exist_ok=True)


def matriz(r):
    a,b,c,d,e,f=r[5:11];return np.array([[a,b,c],[b,d,e],[c,e,f]])


def nis_innov(datos,r,modelo):
    valores=[];innov=r[:,11:14]
    for k in range(len(r)):
        ok=np.isfinite(innov[k]);
        if not ok.any():continue
        if k==0:P=P0
        else:
            anterior=datos[k-1];oculta=anterior['puerta_conocida']==''
            d=(PROB_PUERTA if modelo=='media_y_q' else 0.) if oculta else int(anterior['puerta_conocida'])
            F,_=discretizar(d);q=Q.copy()
            if oculta and modelo=='media_y_q':q[0,0]=VAR_AIRE_OCULTO
            P=F@matriz(r[k-1])@F.T+q
        h=H[ok];S=h@P@h.T+R[np.ix_(ok,ok)];e=innov[k,ok]
        valores.append(float(e@np.linalg.solve(S,e)))
    lag=[]
    for c in range(3):
        a,b=innov[:-1,c],innov[1:,c];ok=np.isfinite(a)&np.isfinite(b)
        lag.append(float(np.corrcoef(a[ok],b[ok])[0,1]))
    return float(np.mean(valores)),np.nanmean(innov,axis=0).tolist(),lag


def comprobar(r,n):
    if r.shape!=(4321,22) or not np.isfinite(r[:,[2,3,4,5,6,7,8,9,10,14,15,16,17,18,19,20,21]]).all():raise FloatingPointError('Salida no finita')
    if np.max(np.abs(r[:,20]-1))>1e-10 or np.any(r[:,17]>r[:,18]):raise FloatingPointError('Pesos o intervalos inválidos')
    if np.any(r[:,19]<1-1e-8) or np.any(r[:,19]>n+1e-6):raise FloatingPointError('Neff inválido')
    if not np.array_equal(r[:,21].astype(bool),(r[:,1]>0)&(r[:,19]<n/2)):raise ValueError('Remuestreo incoherente')
    P=np.array([matriz(z) for z in r]);v=float(np.linalg.eigvalsh(P).min())
    if v< -1e-10:raise FloatingPointError('Covarianza no semidefinida positiva')
    return v


def procesar(grupo):
    semillas=range(101,106) if grupo=='desarrollo' else range(401,406)
    filas=[];fallas=[]
    previo=json.loads((ROOT/'resultados/cierre/detalle_desarrollo.json').read_text(encoding='utf-8'))['filas'] if grupo=='desarrollo' else []
    for seed in semillas:
        for caso in ESCENARIOS:
            datos=leer(ROOT/f'datos/{caso}_{seed}_mediciones.csv')
            estimados={};relojes={};minimos={}
            for modelo in ('original','media_y_q'):
                for n in (200,1000):
                    try:
                        if grupo=='desarrollo' and modelo=='original':
                            with np.load(ROOT/f'resultados/cierre/{caso}_{seed}_estimaciones.npz') as f:r=f[f'pf{n}'].copy()
                            # Verifica correspondencia con el código actual, sin revelar verdad.
                            assert np.array_equal(r[:80],filtrar(datos[:80],n,900000+seed,modelo='original'),equal_nan=True)
                            metodo=f'PF{n}';t=next(x['tiempo_us_muestra_global'] for x in previo if x['semilla']==seed and x['escenario']==caso and x['metodo']==metodo and x['segmento']=='global')
                            t_kf=next(x['tiempo_us_muestra_global'] for x in previo if x['semilla']==seed and x['escenario']==caso and x['metodo']=='KF' and x['segmento']=='global')
                            reloj={'kf_ns':t_kf*len(r)*1000,'pf_ns':t*len(r)*1000}
                        else:
                            reloj={'kf_ns':0,'pf_ns':0};r=filtrar(datos,n,900000+seed,tiempos=reloj,modelo=modelo)
                        minimos[(modelo,n)]=comprobar(r,n);estimados[(modelo,n)]=r;relojes[(modelo,n)]=reloj
                    except Exception as exc:
                        fallas.append({'semilla':seed,'escenario':caso,'modelo':modelo,'N':n,'error':repr(exc)})
                        print('FALLO',fallas[-1],flush=True)
            if len(estimados)!=4:continue
            for modelo in ('original','media_y_q'):
                if not np.array_equal(estimados[(modelo,200)][:,:14],estimados[(modelo,1000)][:,:14],equal_nan=True):raise AssertionError('Distintos KF con igual entrada')
            np.savez_compressed(OUT/f'{grupo}_{caso}_{seed}.npz',**{f'{m}_{n}':v for (m,n),v in estimados.items()})
            # Verdad y eventos solo se consultan al terminar las cuatro ejecuciones.
            verdad=leer(ROOT/f'datos/{caso}_{seed}_verdad.csv')
            assert len(verdad)==len(datos)==4321 and all(float(x['t_s'])==float(y['t_s']) for x,y in zip(datos,verdad))
            tp=np.array([float(x['T_producto_C']) for x in verdad]);t=np.array([float(x['t_s']) for x in verdad])
            with (ROOT/f'datos/{caso}_{seed}_parametros_verdad.json').open(encoding='utf-8') as f:mask=estable(t,json.load(f)['eventos_puerta'])
            for modelo in ('original','media_y_q'):
                r=estimados[(modelo,200)];r2=estimados[(modelo,1000)];nis,imedia,ilag=nis_innov(datos,r,modelo)
                s=np.sqrt(r[:,8]);metodos=[('KF',r[:,3],r[:,3]-1.96*s,r[:,3]+1.96*s,r,relojes[(modelo,200)]['kf_ns']),
                    ('PF200',r[:,15],r[:,17],r[:,18],r,relojes[(modelo,200)]['pf_ns']),
                    ('PF1000',r2[:,15],r2[:,17],r2[:,18],r2,relojes[(modelo,1000)]['pf_ns'])]
                for metodo,y,lo,hi,raw,tiempo in metodos:
                    for segmento,sel in [('global',np.ones(len(tp),dtype=bool)),('estable',mask)]:
                        e=y[sel]-tp[sel];ancho=hi[sel]-lo[sel];cub=(lo[sel]<=tp[sel])&(tp[sel]<=hi[sel])
                        filas.append({'grupo':grupo,'semilla':seed,'escenario':caso,'modelo':modelo,'metodo':metodo,'segmento':segmento,
                          'muestras':int(sel.sum()),'rmse_C':float(np.sqrt(np.mean(e*e))),'sesgo_C':float(e.mean()),'ancho95_C':float(ancho.mean()),
                          'cobertura':float(cub.mean()),'proporcion_ancho_le2':float((ancho<=2).mean()),
                          'nis_medio_global':nis if metodo=='KF' else None,'innov_media_C':imedia if metodo=='KF' else None,'innov_lag1':ilag if metodo=='KF' else None,
                          'neff_medio':None if metodo=='KF' else float(raw[sel,19].mean()),'remuestreos':None if metodo=='KF' else int(raw[sel,21].sum()),
                          'tiempo_us_muestra':float(tiempo/len(tp)/1000),'autovalor_min_P':minimos[(modelo,1000 if metodo=='PF1000' else 200)]})
            print(grupo,seed,caso,'terminado',flush=True)
    (OUT/f'detalle_{grupo}.json').write_text(json.dumps({'filas':filas,'fallas':fallas},ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    if fallas:raise RuntimeError(f'{len(fallas)} fallas; ver detalle')
    resumen=[]
    for caso in ESCENARIOS:
        for modelo in ('original','media_y_q'):
            for metodo in ('KF','PF200','PF1000'):
                for segmento in ('global','estable'):
                    sub=[x for x in filas if x['escenario']==caso and x['modelo']==modelo and x['metodo']==metodo and x['segmento']==segmento]
                    if len(sub)!=5:raise ValueError('Faltan trayectorias')
                    x={'grupo':grupo,'escenario':caso,'modelo':modelo,'metodo':metodo,'segmento':segmento,'trayectorias':5,'fallas_numericas':0}
                    for clave in ('rmse_C','sesgo_C','ancho95_C','cobertura','proporcion_ancho_le2','tiempo_us_muestra'):
                        a=np.array([z[clave] for z in sub]);x[clave+'_media']=float(a.mean());x[clave+'_sd']=float(a.std(ddof=1));x[clave+'_min']=float(a.min());x[clave+'_max']=float(a.max())
                    if metodo=='KF':x['nis_medio']=float(np.mean([z['nis_medio_global'] for z in sub]))
                    else:x['neff_medio']=float(np.mean([z['neff_medio'] for z in sub]));x['remuestreos_total']=int(sum(z['remuestreos'] for z in sub))
                    resumen.append(x)
    cols=list(dict.fromkeys(k for x in resumen for k in x))
    with (OUT/f'tabla_{grupo}.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(resumen)
    print('Resultados:',len(filas),'filas; fallas',len(fallas),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--grupo',choices=['desarrollo','final'],required=True);procesar(parser.parse_args().grupo)
