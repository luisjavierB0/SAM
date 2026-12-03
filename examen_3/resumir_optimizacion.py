"""Tabla única y criterio de adopción fijado antes de evaluación independiente."""
import csv
import json
from pathlib import Path
import numpy as np
from evaluar_optimizacion import OUT


def main():
    filas=[]
    for grupo in ('desarrollo','final'):
        with (OUT/f'detalle_{grupo}.json').open(encoding='utf-8') as f:d=json.load(f)
        if d['fallas']:raise ValueError('Hay fallas numéricas en la evaluación')
        filas.extend(d['filas'])
    tabla=[]
    for grupo in ('desarrollo','final'):
        for caso in ('nominal','puerta_oculta','perdida','falla'):
            for modelo in ('original','media_y_q'):
                for metodo in ('KF','PF200','PF1000'):
                    for segmento in ('global','estable'):
                        a=[x for x in filas if (x['grupo'],x['escenario'],x['modelo'],x['metodo'],x['segmento'])==(grupo,caso,modelo,metodo,segmento)]
                        assert len(a)==5
                        row={'grupo':grupo,'escenario':caso,'modelo':modelo,'metodo':metodo,'segmento':segmento,'trayectorias':5,'fallas_numericas':0}
                        for campo in ('rmse_C','sesgo_C','ancho95_C','cobertura','proporcion_ancho_le2','tiempo_us_muestra'):
                            v=np.array([x[campo] for x in a]);row[campo+'_media']=v.mean();row[campo+'_sd']=v.std(ddof=1);row[campo+'_min']=v.min();row[campo+'_max']=v.max()
                        if metodo=='KF':
                            row['nis_medio']=np.mean([x['nis_medio_global'] for x in a])
                            for i,n in enumerate(('rtd','ntc','pared')):
                                row[f'innov_{n}_media_C']=np.mean([x['innov_media_C'][i] for x in a])
                                row[f'innov_{n}_lag1']=np.mean([x['innov_lag1'][i] for x in a])
                        else:
                            row['neff_medio']=np.mean([x['neff_medio'] for x in a]);row['remuestreos_total']=sum(x['remuestreos'] for x in a)
                        tabla.append(row)
    columnas=list(dict.fromkeys(k for r in tabla for k in r))
    with (OUT/'tabla_comparacion_optimizada.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=columnas);w.writeheader();w.writerows(tabla)
    # En nominal con puerta informada no debe cambiar ni una estimación.
    for grupo,seeds in [('desarrollo',range(101,106)),('final',range(401,406))]:
        for seed in seeds:
            with np.load(OUT/f'{grupo}_nominal_{seed}.npz') as f:
                for n in (200,1000):
                    if not np.array_equal(f[f'original_{n}'],f[f'media_y_q_{n}'],equal_nan=True):
                        raise AssertionError('La configuración alteró el caso nominal con puerta conocida')
    resultado={}
    for metodo in ('KF','PF200','PF1000'):
        cambios=[];rmse_antes=[];rmse_despues=[];anchos=[]
        for caso in ('puerta_oculta','perdida','falla'):
            def obtener(modelo,segmento):return next(x for x in tabla if x['grupo']=='final' and x['escenario']==caso and x['modelo']==modelo and x['metodo']==metodo and x['segmento']==segmento)
            a=obtener('original','estable');b=obtener('media_y_q','estable')
            cambios.append(float(b['cobertura_media']-a['cobertura_media']));anchos.append(float(b['proporcion_ancho_le2_min']))
            rmse_antes.append(float(obtener('original','global')['rmse_C_media']));rmse_despues.append(float(obtener('media_y_q','global')['rmse_C_media']))
        relacion=float(np.mean(rmse_despues)/np.mean(rmse_antes))
        resultado[metodo]={'delta_cobertura_por_escenario':cambios,'delta_cobertura_media':float(np.mean(cambios)),
            'relacion_rmse':relacion,'todos_anchos_le2':all(x==1 for x in anchos),
            'criterio_cumplido':bool(np.mean(cambios)>0 and min(cambios)>=-.05 and relacion<=1.1 and all(x==1 for x in anchos))}
    resultado['adoptar']=all(resultado[x]['criterio_cumplido'] for x in ('KF','PF200','PF1000'))
    (OUT/'criterio_adopcion.json').write_text(json.dumps(resultado,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(resultado,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
