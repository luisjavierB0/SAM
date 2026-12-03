"""Diferencias descriptivas de señales A/B; verdad reservada para evaluación."""
import json
import numpy as np
from comparacion_ab import ROOT,SALIDA,adaptar,mascara_estable
from campana import leer


def main():
    detalles=[]
    for seed in range(101,106):
        filas={}
        for fuente,ruta in [('propio',ROOT/'datos'),('oficial',SALIDA/'datos_oficiales')]:
            m=adaptar(leer(ruta/f'nominal_{seed}_mediciones.csv'),'nominal')
            v=leer(ruta/f'nominal_{seed}_verdad.csv')
            ta=np.array([float(x['T_aire_C']) for x in v]);tw=np.array([float(x['T_pared_C']) for x in v])
            z=np.array([[float(x[k]) for k in ('T_RTD_C','T_NTC_C','T_pared_C')] for x in m])
            e=z-np.column_stack([ta,ta,tw]);d=np.array([int(float(x['puerta_real'])) for x in v])
            filas[fuente]={'m':m,'d':d,'errores':e}
            detalles.append({'semilla':seed,'fuente':fuente,'error_medio_C':e.mean(axis=0).tolist(),
                'desviacion_error_C':e.std(axis=0).tolist(),'error_rmse_C':np.sqrt(np.mean(e**2,axis=0)).tolist(),
                'eventos_observados':int(np.sum((d==1)&(np.r_[0,d[:-1]]==0))),
                'tiempo_puerta_abierta_muestreado_s':int(d.sum()*10),'muestras_estables':int(mascara_estable(v).sum()),
                'T_amb_C':float(m[0]['T_amb_C'])})
        for x in detalles[-2:]:
            x['coincidencia_puerta_entre_fuentes']=float(np.mean(filas['propio']['d']==filas['oficial']['d']))
            x['coincidencia_q_entre_fuentes']=float(np.mean([float(a['q_frio_W'])==float(b['q_frio_W']) for a,b in zip(filas['propio']['m'],filas['oficial']['m'])]))
    resumen={}
    for fuente in ('propio','oficial'):
        x=[z for z in detalles if z['fuente']==fuente]
        resumen[fuente]={'error_medio_C':np.mean([z['error_medio_C'] for z in x],axis=0).tolist(),
             'rmse_lectura_C':np.mean([z['error_rmse_C'] for z in x],axis=0).tolist(),
             'error_medio_min_C':np.min([z['error_medio_C'] for z in x],axis=0).tolist(),
             'error_medio_max_C':np.max([z['error_medio_C'] for z in x],axis=0).tolist(),
             'eventos_media':float(np.mean([z['eventos_observados'] for z in x])),
             'coincidencia_puerta_media':float(np.mean([z['coincidencia_puerta_entre_fuentes'] for z in x])),
             'coincidencia_q_media':float(np.mean([z['coincidencia_q_entre_fuentes'] for z in x]))}
    (SALIDA/'senales_descriptivas.json').write_text(json.dumps({'orden_canales':['RTD','NTC','pared'],'resumen':resumen,'detalles':detalles},ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(resumen,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
