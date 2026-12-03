"""Evaluación E3 por trayectoria y segmento; la verdad se abre tras filtrar."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from campana import ROOT,ESCENARIOS,leer,estable,alarmas
from estimadores import filtrar

OUT=ROOT/'resultados'/'cierre'


def main(grupo):
    semillas=range(101,106) if grupo=='desarrollo' else range(301,306)
    OUT.mkdir(exist_ok=True); filas=[]; fallas=[]
    for seed in semillas:
        for caso in ESCENARIOS:
            mediciones=leer(ROOT/f'datos/{caso}_{seed}_mediciones.csv')
            resultados={}; tiempos={}
            for n in (200,1000):
                reloj={'kf_ns':0,'pf_ns':0}
                try:
                    r=filtrar(mediciones,n=n,semilla=900000+seed,tiempos=reloj)
                    if not np.isfinite(r[:,[2,3,4,5,6,7,8,9,10,14,15,16,17,18,19,20,21]]).all():raise FloatingPointError('Estimación no finita')
                    if np.max(np.abs(r[:,20]-1))>1e-10:raise FloatingPointError('Pesos no normalizados')
                    resultados[n]=r;tiempos[n]=reloj
                except Exception as exc:
                    fallas.append({'semilla':seed,'escenario':caso,'N':n,'error':repr(exc)})
            if len(resultados)!=2:continue
            r=resultados[200];r2=resultados[1000]
            if not np.array_equal(r[:,:14],r2[:,:14],equal_nan=True):raise AssertionError('Los filtros no comparten KF')
            np.savez_compressed(OUT/f'{caso}_{seed}_estimaciones.npz',pf200=r,pf1000=r2)
            # No se abre la verdad hasta terminar y guardar los resultados de ambos filtros.
            v=leer(ROOT/f'datos/{caso}_{seed}_verdad.csv')
            if len(v)!=len(mediciones) or any(float(a['t_s'])!=float(b['t_s']) for a,b in zip(mediciones,v)):raise ValueError('Tiempos incompatibles')
            tp=np.array([float(x['T_producto_C']) for x in v]);t=np.array([float(x['t_s']) for x in v])
            with (ROOT/f'datos/{caso}_{seed}_parametros_verdad.json').open(encoding='utf-8') as f:eventos=json.load(f)['eventos_puerta']
            estable_=estable(t,eventos)
            segmentos={'global':np.ones(len(t),dtype=bool),'estable_puerta':estable_,'puerta_no_estable':~estable_}
            if caso=='perdida':segmentos['evento_perdida']=(21600<=t)&(t<22200)
            if caso=='falla':segmentos['evento_falla']=(14400<=t)&(t<21600)
            sigma=np.sqrt(r[:,8]); metodos={
              'KF':(r[:,3],r[:,3]-1.96*sigma,r[:,3]+1.96*sigma,tiempos[200]['kf_ns']),
              'PF200':(r[:,15],r[:,17],r[:,18],tiempos[200]['pf_ns']),
              'PF1000':(r2[:,15],r2[:,17],r2[:,18],tiempos[1000]['pf_ns'])}
            for metodo,(media,lo,hi,tiempo) in metodos.items():
                if np.any(lo>hi):raise ValueError('Intervalo invertido')
                for segmento,mask in segmentos.items():
                    if not mask.any():continue
                    e=media[mask]-tp[mask];anchos=hi[mask]-lo[mask]
                    filas.append({'grupo':grupo,'semilla':seed,'escenario':caso,'metodo':metodo,'segmento':segmento,
                      'muestras':int(mask.sum()),'sesgo_C':float(e.mean()),'rmse_C':float(np.sqrt(np.mean(e**2))),
                      'ancho95_C':float(anchos.mean()),'cobertura95':float(((lo[mask]<=tp[mask])&(tp[mask]<=hi[mask])).mean()),
                      'proporcion_ancho_le_2':float((anchos<=2).mean()),'tiempo_us_muestra_global':float(tiempo/len(tp)/1000),
                      'neff_medio':None if metodo=='KF' else float((r if metodo=='PF200' else r2)[mask,19].mean()),
                      'remuestreos':None if metodo=='KF' else int((r if metodo=='PF200' else r2)[mask,21].sum()),
                      'alarmas_global':alarmas(tp,lo,hi) if segmento=='global' else None})
            print(grupo,seed,caso,'completado',flush=True)
    with (OUT/f'detalle_{grupo}.json').open('w',encoding='utf-8') as f:json.dump({'filas':filas,'fallas':fallas},f,indent=2,ensure_ascii=False,allow_nan=False)
    if fallas:raise RuntimeError(f'{len(fallas)} fallas numéricas; ver detalle')
    resumen=[]
    for caso in ESCENARIOS:
        for metodo in ('KF','PF200','PF1000'):
            for segmento in ('global','estable_puerta','puerta_no_estable','evento_perdida','evento_falla'):
                sub=[x for x in filas if x['escenario']==caso and x['metodo']==metodo and x['segmento']==segmento]
                if not sub:continue
                if len(sub)!=5:raise ValueError('Faltan trayectorias en segmento')
                row={'grupo':grupo,'escenario':caso,'metodo':metodo,'segmento':segmento,'trayectorias':len(sub),'muestras':sum(x['muestras'] for x in sub)}
                for clave in ('sesgo_C','rmse_C','ancho95_C','cobertura95','proporcion_ancho_le_2','tiempo_us_muestra_global'):
                    a=np.array([x[clave] for x in sub]);row[clave+'_media']=float(a.mean());row[clave+'_min']=float(a.min());row[clave+'_max']=float(a.max());row[clave+'_sd_entre_trayectorias']=float(a.std(ddof=1))
                if metodo!='KF':row['neff_medio']=float(np.mean([x['neff_medio'] for x in sub]));row['remuestreos_total']=int(sum(x['remuestreos'] for x in sub))
                resumen.append(row)
    with (OUT/f'resumen_{grupo}.json').open('w',encoding='utf-8') as f:json.dump(resumen,f,indent=2,ensure_ascii=False,allow_nan=False)
    print('Filas:',len(filas),'Fallas numéricas:',len(fallas),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--grupo',choices=['desarrollo','final'],required=True);main(parser.parse_args().grupo)
