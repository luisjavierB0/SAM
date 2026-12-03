"""Campaña E3: filtros solo con observables; evaluación posterior con verdad."""
import argparse
import csv
import json
import math
from pathlib import Path
import numpy as np
from estimadores import filtrar

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'resultados'/'campana'
ESCENARIOS=('nominal','puerta_oculta','perdida','falla')


def leer(p):
    with p.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))


def estable(tiempos,eventos):
    salida=[]; j=0; cierre=0.
    for t in tiempos:
        while j<len(eventos) and eventos[j][1]<=t:
            cierre=eventos[j][1];j+=1
        abierta=j<len(eventos) and eventos[j][0]<=t<eventos[j][1]
        salida.append(not abierta and t-cierre>=600)
    return np.array(salida)


def alarmas(verdad,lo,hi):
    dentro=(lo>=-50)&(hi<=-15);fuera=(lo>-15)|(hi<-50);indeterminado=~(dentro|fuera)
    real_fuera=(verdad< -50)|(verdad> -15)
    falsos=int(np.sum(fuera&~real_fuera));omisiones=int(np.sum(dentro&real_fuera))
    episodios=[]; i=0
    while i<len(verdad):
        if not real_fuera[i]: i+=1;continue
        inicio=i;arriba=verdad[i]>-15
        while i<len(verdad) and real_fuera[i] and (verdad[i]>-15)==arriba:i+=1
        deteccion=(lo[inicio:i]>-15) if arriba else (hi[inicio:i]<-50)
        indices=np.flatnonzero(deteccion)
        episodios.append(int(indices[0]*10) if len(indices) else None)
    return {'falsas_alarmas_muestras':falsos,'omisiones_muestras':omisiones,
            'muestras_fuera_reales':int(real_fuera.sum()),'indeterminadas_muestras':int(indeterminado.sum()),
            'episodios_reales':len(episodios),'demoras_s':episodios}


def metricas(metodo,estim,verdad,mask,tiempo_ns,fallas=0):
    tp=verdad;valido=np.isfinite(estim['media']);err=estim['media'][valido]-tp[valido]
    out={'metodo':metodo,'muestras':int(len(err)),'sesgo_C':float(err.mean()),'rmse_C':float(np.sqrt(np.mean(err**2))),
         'tiempo_us_muestra':None if metodo=='RTD_ingenua' else float(tiempo_ns/len(tp)/1000),'fallas_numericas':fallas}
    if 'lo' not in estim:
        return out | {'ancho95_C':None,'cobertura95':None,'proporcion_estable_ancho_le2':None,'alarmas':None}
    lo=estim['lo'];hi=estim['hi'];valido &= np.isfinite(lo)&np.isfinite(hi)
    if not np.all(lo[valido]<=hi[valido]):raise ValueError('Intervalo invertido')
    estables=mask&valido
    out.update({'ancho95_C':float((hi[valido]-lo[valido]).mean()),
                'cobertura95':float(((lo[valido]<=tp[valido])&(tp[valido]<=hi[valido])).mean()),
                'proporcion_estable_ancho_le2':float(((hi[estables]-lo[estables])<=2).mean()) if estables.any() else None,
                'muestras_estables':int(estables.sum()),'alarmas':alarmas(tp[valido],lo[valido],hi[valido])})
    return out


def calcular(grupo):
    seeds=range(101,106) if grupo=='desarrollo' else range(201,206)
    OUT.mkdir(parents=True,exist_ok=True)
    filas=[]; fallas=[]
    for seed in seeds:
        for escenario in ESCENARIOS:
            ruta=ROOT/f'datos/{escenario}_{seed}_mediciones.csv'; mediciones=leer(ruta)
            resultados={};tiempos={}
            for n in (200,1000):
                contador={'kf_ns':0,'pf_ns':0}
                try:
                    resultados[n]=filtrar(mediciones,n=n,semilla=900000+seed,tiempos=contador)
                    if not np.isfinite(resultados[n][:,[2,3,4,5,6,7,8,9,10,14,15,16,17,18,19,20,21]]).all():
                        raise FloatingPointError('Salida no finita')
                    if np.max(np.abs(resultados[n][:,20]-1))>1e-10:raise FloatingPointError('Pesos no normalizados')
                    tiempos[n]=contador
                except Exception as exc:
                    fallas.append({'escenario':escenario,'semilla':seed,'N':n,'error':repr(exc)})
                    print('ERROR',fallas[-1],flush=True)
            if len(resultados)!=2:continue
            r=resultados[200];r2=resultados[1000]
            if not np.array_equal(r[:,:14],r2[:,:14],equal_nan=True):raise AssertionError('KF inconsistente entre PF')
            np.savez_compressed(OUT/f'{escenario}_{seed}_estimaciones.npz',pf200=r,pf1000=r2)
            # La verdad se abre solamente después de finalizar y guardar ambas estimaciones.
            v=leer(ROOT/f'datos/{escenario}_{seed}_verdad.csv')
            if len(v)!=len(mediciones) or any(float(a['t_s'])!=float(b['t_s']) for a,b in zip(mediciones,v)):raise ValueError('Tiempos incompatibles')
            tp=np.array([float(x['T_producto_C']) for x in v]);t=np.array([float(x['t_s']) for x in v])
            with (ROOT/f'datos/{escenario}_{seed}_parametros_verdad.json').open(encoding='utf-8') as f: eventos=json.load(f)['eventos_puerta']
            mask=estable(t,eventos)
            sigma=np.sqrt(r[:,8]);kf={'media':r[:,3],'lo':r[:,3]-1.96*sigma,'hi':r[:,3]+1.96*sigma}
            naive={'media':np.array([float(x['T_RTD_C']) if x['T_RTD_C'] else np.nan for x in mediciones])}
            items=[('KF',kf,tiempos[200]['kf_ns']),('PF200',{'media':r[:,15],'lo':r[:,17],'hi':r[:,18]},tiempos[200]['pf_ns']),
                   ('PF1000',{'media':r2[:,15],'lo':r2[:,17],'hi':r2[:,18]},tiempos[1000]['pf_ns']),('RTD_ingenua',naive,0)]
            for metodo,estim,tiempo in items:
                met=metricas(metodo,estim,tp,mask,tiempo);met.update({'grupo':grupo,'escenario':escenario,'semilla':seed})
                if metodo=='KF':
                    met['innovacion_media_C']=np.nanmean(r[:,11:14],axis=0).tolist();met['innovacion_std_C']=np.nanstd(r[:,11:14],axis=0).tolist()
                    met['Ppp_medio_C2']=float(r[:,8].mean())
                if metodo.startswith('PF'):
                    x=r if metodo=='PF200' else r2
                    met['neff_medio']=float(x[:,19].mean());met['remuestreos']=int(x[:,-1].sum())
                filas.append(met)
            print(grupo,seed,escenario,'completado',flush=True)
    with (OUT/f'detalle_{grupo}.json').open('w',encoding='utf-8') as f:json.dump({'resultados':filas,'fallas':fallas},f,indent=2,ensure_ascii=False,allow_nan=False)
    if fallas: raise RuntimeError(f'{len(fallas)} ejecuciones fallaron; ver detalle')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--grupo',required=True,choices=['desarrollo','prueba']);a=parser.parse_args();calcular(a.grupo)
