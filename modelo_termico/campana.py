"""Campaña E2: escenarios emparejados; tiempos en s, temperaturas en °C."""
import csv
import json
import math
import random
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import beta as beta_dist
from calibracion import CAL, N, ajustar, registrar_banos
from instrumentacion import sortear_parametros
from congelador import aperturas_aleatorias

SALIDA = Path(__file__).resolve().parent/'resultados'/'campana'
NOMBRES = ('nominal','sello_duplicado','falla','mejora_ntc')
BASE = np.array([6000,60000,30000,8,3,.8,.15,12.])


def preparar(semillas):
    parametros=[]; ambientes=[]; puertas=[]; instrumentos=[]; coefs=[]; ruidos=[]
    for semilla in semillas:
        rng=random.Random(int(semilla)); parametros.append(BASE*np.array([rng.uniform(.9,1.1) for _ in BASE]))
        ambientes.append(rng.uniform(23,27)); puertas.append(aperturas_aleatorias(int(semilla)+1000000))
        p=sortear_parametros(int(semilla)+2000000); instrumentos.append(p)
        coefs.append(ajustar(registrar_banos(p,CAL,random.Random(int(semilla)+3000000))))
        ruidos.append(np.random.default_rng(int(semilla)+4000000).standard_normal((4321,6)).astype(np.float32))
    return np.array(parametros),np.array(ambientes),puertas,instrumentos,np.array(coefs),np.array(ruidos)


def simular(semillas, dt=1., registrar=True, traza=False, inicio_falla=14400., fin_falla=21600.):
    if not 0 <= inicio_falla <= fin_falla <= 43200: raise ValueError('Ventana de falla fuera del horizonte')
    parametros,ambiente,puertas,inst,coef,ruidos=preparar(semillas)
    # Un segundo evento dentro del mismo paso requiere dividir el paso adicionalmente.
    if any(c < math.ceil(b/dt)*dt for eventos in puertas for (_,b),(c,_) in zip(eventos,eventos[1:])):
        raise ValueError('Dos aperturas comparten un paso de integración; reduzca dt')
    n=len(semillas); p=parametros.T; ca,cp,cw,gaw,gap,gwe,gs,gd=p
    x=np.tile(np.array([-25.,-25.,-20.45]),(3,n,1)); on=np.zeros((3,n),bool)
    indice=np.zeros(n,dtype=int); inicio=np.array([e[0][0] if e else np.inf for e in puertas]); fin=np.array([e[0][1] if e else np.inf for e in puertas])
    ultimo_cierre=np.zeros(n); maximo=np.full((3,n),-np.inf); fuera=np.zeros((3,n)); referencia=np.zeros(n); recuperacion=np.full(n,np.nan); racha=np.zeros(n)
    errores=np.empty((4,2,n,4321),dtype=np.float32) if registrar else None
    estable=np.empty((n,4321),dtype=bool) if registrar else None
    pared_error=np.empty((4,n,4321),dtype=np.float32) if registrar else None
    saturaciones=np.zeros((4,2),dtype=int); muestra=0
    estados=np.empty((3,n,4321,3)) if traza else None
    potencias=np.empty((3,n,4321)) if traza else None
    puertas_muestra=np.empty((n,4321),dtype=int) if traza else None
    energia=np.zeros((3,n))
    r0=np.array([i['r0'] for i in inst]); alfa=np.array([i['alpha'] for i in inst]);r25=np.array([i['r25'] for i in inst]); beta=np.array([i['beta'] for i in inst]); sesgos=np.array([i['sesgos_C'] for i in inst])
    def f(z,puerta,q):
        a,pr,w=z[:,:,0],z[:,:,1],z[:,:,2]
        sello=np.broadcast_to(gs,(3,n)).copy(); sello[1]*=2
        return np.stack(((gaw*(w-a)+gap*(pr-a)+(sello+gd*puerta)*(ambiente-a)-q)/ca,
                         gap*(a-pr)/cp,(gwe*(ambiente-w)+gaw*(a-w))/cw),axis=2)
    pasos=int(43200/dt)
    for k in range(pasos+1):
        t=k*dt
        terminadas=fin<=t+1e-9
        for j in np.flatnonzero(terminadas):
            ultimo_cierre[j]=fin[j]; indice[j]+=1
            if indice[j]<len(puertas[j]): inicio[j],fin[j]=puertas[j][indice[j]]
            else: inicio[j]=fin[j]=np.inf
        if t == 14400: referencia=x[2,:,1].copy()
        maximo=np.maximum(maximo,x[:,:,1])
        if t>=21600:
            dentro=np.abs(x[2,:,1]-referencia)<=.5
            racha=np.where(dentro,racha+dt,0)
            lista=np.isnan(recuperacion)&(racha>=600)
            recuperacion[lista]=t-600+dt-21600
        if registrar and k % int(10/dt)==0:
            if traza:
                estados[:,:,muestra]=x
                potencias[:,:,muestra]=np.where(on,250.,0.)
                if inicio_falla <= t < fin_falla: potencias[2,:,muestra]=0
                puertas_muestra[:,muestra]=(inicio<=t)&(t<fin)
            estable[:,muestra]=(t-ultimo_cierre>=600)&~((inicio<=t)&(t<fin))
            a=np.concatenate((x[:,:,0],x[0:1,:,0]),axis=0); w=np.concatenate((x[:,:,2],x[0:1,:,2]),axis=0)
            z=ruidos[:,muestra,:]; r=r0*(1+alfa*(a+sesgos[:,0]+.15*z[:,0]));v=3.3*r/(100+r)
            cod=np.rint(np.clip(v/3.3,0,1)*65535).astype(int); saturaciones[:,0]+=np.sum((cod==0)|(cod==65535),axis=1)
            if np.any((cod==0)|(cod==65535)): raise ValueError('Saturación RTD detectada')
            vr=cod*3.3/65535; rec=(100*vr/(3.3-vr)/100-1)/.00385
            errores[:,0,:,muestra]=coef[:,0,0]*rec+coef[:,0,1]-a
            rec_ntc=[]
            for j in range(4):
                temp=a+sesgos[:,1]+.35*z[:,1+j]
                rn=r25*np.exp(beta*(1/(temp+273.15)-1/298.15));vn=3.3/(1+100000/rn)
                codn=np.rint(np.clip(vn/3.3,0,1)*65535).astype(int)
                if j==0: saturaciones[:,1]+=np.sum((codn==0)|(codn==65535),axis=1)
                if np.any((codn==0)|(codn==65535)): raise ValueError('Saturación NTC detectada')
                vn=codn*3.3/65535; rec_ntc.append(1/(1/298.15+np.log((100000*vn/(3.3-vn))/10000)/3950)-273.15)
            base=rec_ntc[0]; mejor=np.mean(np.stack(rec_ntc),axis=0)
            salida=coef[:,1,0]*base+coef[:,1,1]; salida[3]=coef[:,1,0]*mejor[3]+coef[:,1,1]
            errores[:,1,:,muestra]=salida-a
            pared_error[:,:,muestra]=sesgos[:,2]+.2*z[:,5]
            muestra+=1
        if k==pasos: break
        fuera+=((x[:,:,1] < -50)|(x[:,:,1]>-15))*dt
        # Fracción real de apertura en el paso: preserva tiempos continuos de eventos.
        d=np.maximum(0,np.minimum(t+dt,fin)-np.maximum(t,inicio))/dt
        d=np.broadcast_to(d,(3,n))
        fallo=np.array([[False],[False],[inicio_falla<=t<fin_falla]])
        q=np.where(on & ~fallo,250.,0.)
        dx=f(x,d,q); pred=x+dt*dx
        umbral=np.where(on,-26.,-24.)
        cruza=np.where(on,pred[:,:,0]<=umbral,pred[:,:,0]>=umbral)
        fraccion=np.divide(umbral-x[:,:,0],pred[:,:,0]-x[:,:,0],out=np.ones((3,n)),where=cruza)
        fraccion=np.clip(fraccion,0,1)
        q2=np.where((~on) & ~fallo,250.,0.)
        qmedia=np.where(cruza,q*fraccion+q2*(1-fraccion),q)
        energia+=qmedia*dt
        # RK2 y evento de histéresis interpolado dentro del paso.
        x=x+dt*f(x+dt*f(x,d,qmedia)/2,d,qmedia)
        on=np.logical_xor(on,cruza)
    return {'errores':errores,'estable':estable,'pared_error':pared_error,'maximo':maximo,'fuera':fuera,
            'recuperacion':recuperacion,'parametros':parametros,'ambiente':ambiente,'puertas':puertas,'saturaciones':saturaciones,
            'estados':estados,'potencias':potencias,'puertas_muestra':puertas_muestra,'energia_frio_J':energia}


def estadisticas(datos, limites):
    errores=datos['errores']; mascara=datos['estable']; resumen={}
    for s,nombre in enumerate(NOMBRES):
        resumen[nombre]={}
        for c,canal in enumerate(('RTD','NTC')):
            e=errores[s,c]; lo,hi=limites[s,c]; ancho=hi-lo
            for tipo,mask in [('estable',mascara),('perturbada',~mascara)]:
                v=e[mask]; cubre=(v>=lo)&(v<=hi)
                resumen[nombre][f'{canal}_{tipo}']={'muestras':int(v.size),'sesgo_C':float(v.mean()),'rmse_C':float(np.sqrt(np.mean(v*v))),
                    'ancho_95_C':float(ancho),'cobertura':float(cubre.mean()),'proporcion_ancho_le_2':float(ancho<=2)}
        pe=datos['pared_error'][s]; lo,hi=limites[s,2]; ancho=hi-lo
        for tipo,mask in [('estable',mascara),('perturbada',~mascara)]:
            v=pe[mask]
            resumen[nombre][f'pared_{tipo}']={'muestras':int(v.size),'sesgo_C':float(v.mean()),'rmse_C':float(np.sqrt(np.mean(v*v))),
                'ancho_95_C':float(ancho),'cobertura':float(((v>=lo)&(v<=hi)).mean()),'proporcion_ancho_le_2':float(ancho<=2)}
    return resumen


def convergencia(datos):
    res=[]
    for i,nombre in enumerate(NOMBRES):
        fisico=0 if i==3 else i
        for n in (100,200,400,800):
            if n>datos['maximo'].shape[1]: continue
            maximos=datos['maximo'][fisico,:n]; fuera=datos['fuera'][fisico,:n]; k=int(np.sum(fuera>0)); phat=k/n
            inferior=0 if k==0 else float(beta_dist.ppf(.025,k,n-k+1))
            superior=1 if k==n else float(beta_dist.ppf(.975,k+1,n-k))
            # Intervalo no paramétrico aproximado para percentil 95 mediante ordenamientos binomiales.
            from scipy.stats import binom
            lo=max(0,int(binom.ppf(.025,n,.95))-1);hi=min(n-1,int(binom.ppf(.975,n,.95)))
            orden=np.sort(maximos)
            res.append({'escenario':nombre,'n':n,'excursiones':k,'prob_excursion':phat,'prob_ic95_inferior':inferior,'prob_ic95_superior':superior,
                        'max_tp_p95_C':float(np.percentile(maximos,95)),'p95_ic95_inferior_C':float(orden[lo]),'p95_ic95_superior_C':float(orden[hi]),
                        'tiempo_fuera_medio_s':float(fuera.mean()),'tiempo_fuera_max_s':float(fuera.max())})
    return res


def guardar_csv(ruta,filas):
    with ruta.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=filas[0].keys());w.writeheader();w.writerows(filas)


def main():
    SALIDA.mkdir(exist_ok=True)
    print('Desarrollo: 100 trayectorias',flush=True)
    desarrollo=simular(range(610000,610100))
    limites=np.empty((4,3,2))
    for s in range(4):
        for c in range(2): limites[s,c]=np.percentile(desarrollo['errores'][s,c][desarrollo['estable']],[2.5,97.5])
        limites[s,2]=np.percentile(desarrollo['pared_error'][s][desarrollo['estable']],[2.5,97.5])
    with (SALIDA/'limites_fijados_desarrollo.json').open('w',encoding='utf-8') as f:
        json.dump({'semillas_desarrollo':[610000,610099],'limites_error_C':dict(zip(NOMBRES,limites.tolist())),
                   'mejora':'media de cuatro lecturas NTC independientes por instante'},f,indent=2,ensure_ascii=False)
    del desarrollo
    print('Prueba: 800 trayectorias',flush=True)
    datos=simular(range(710000,710800))
    metricas=estadisticas(datos,limites); conv=convergencia(datos)
    guardar_csv(SALIDA/'convergencia.csv',conv)
    with (SALIDA/'metricas.json').open('w',encoding='utf-8') as f: json.dump(metricas,f,indent=2,ensure_ascii=False)
    filas=[]
    for i in range(800):
        for j,nombre in enumerate(NOMBRES):
            fis=0 if j==3 else j
            filas.append({'semilla':710000+i,'escenario':nombre,'max_tp_C':datos['maximo'][fis,i], 'tiempo_fuera_s':datos['fuera'][fis,i],
                          'recuperacion_s':datos['recuperacion'][i] if j==2 and np.isfinite(datos['recuperacion'][i]) else ''})
    guardar_csv(SALIDA/'trayectorias_resumen.csv',filas)
    fig,ax=plt.subplots(1,2,figsize=(10,4),constrained_layout=True)
    for nombre in NOMBRES[:3]:
        v=[x for x in conv if x['escenario']==nombre]
        ax[0].plot([x['n'] for x in v],[x['prob_excursion'] for x in v],marker='o',label=nombre)
        ax[1].plot([x['n'] for x in v],[x['max_tp_p95_C'] for x in v],marker='o',label=nombre)
    ax[0].set_ylabel('Probabilidad observada de excursión');ax[1].set_ylabel('Percentil 95 de máxima Tp (°C)')
    for a in ax: a.set_xlabel('Trayectorias anidadas');a.grid(alpha=.3);a.legend()
    fig.savefig(SALIDA/'convergencia.png',dpi=150);plt.close(fig)
    print(json.dumps({'convergencia':conv,'metricas':metricas,'recuperaciones_observadas':int(np.isfinite(datos['recuperacion']).sum()),
        'saturaciones':datos['saturaciones'].tolist()},ensure_ascii=False,indent=2),flush=True)


if __name__=='__main__': main()
