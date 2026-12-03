"""Agrega los resultados de las cinco semillas por grupo y escenario."""
import csv
import json
import math
from pathlib import Path
import numpy as np
from campana import OUT,ESCENARIOS


def main():
    resumen=[]
    for grupo in ('desarrollo','prueba'):
        with (OUT/f'detalle_{grupo}.json').open(encoding='utf-8') as f: reporte=json.load(f)
        for escenario in ESCENARIOS:
            for metodo in ('KF','PF200','PF1000','RTD_ingenua'):
                filas=[x for x in reporte['resultados'] if x['escenario']==escenario and x['metodo']==metodo]
                if len(filas)!=5:raise ValueError(f'Faltan ejecuciones {grupo} {escenario} {metodo}')
                pesos=np.array([x['muestras'] for x in filas]);n=pesos.sum()
                avg=lambda k:float(np.average([x[k] for x in filas],weights=pesos))
                row={'grupo':grupo,'escenario':escenario,'metodo':metodo,'semillas':5,'muestras':int(n),
                     'sesgo_C':avg('sesgo_C'),'rmse_C':float(np.sqrt(np.average([x['rmse_C']**2 for x in filas],weights=pesos))),
                     'ancho95_C':None,'cobertura95':None,'proporcion_estable_ancho_le2':None,
                     'tiempo_us_muestra':None if metodo=='RTD_ingenua' else avg('tiempo_us_muestra'),'fallas_numericas':len([x for x in reporte['fallas'] if x['escenario']==escenario]),
                     'falsas_alarmas_muestras':None,'tasa_falsas_alarmas':None,'omisiones_muestras':None,'tasa_omisiones':None,
                     'indeterminadas_muestras':None,'episodios_reales':None,'demora_media_s':None,'episodios_no_detectados':None,
                     'innov_rtd_media_C':None,'innov_ntc_media_C':None,'innov_pared_media_C':None,'Ppp_medio_C2':None,
                     'neff_medio':None,'remuestreos_total':None}
                if metodo!='RTD_ingenua':
                    row['ancho95_C']=avg('ancho95_C');row['cobertura95']=avg('cobertura95')
                    est=np.array([x['muestras_estables'] for x in filas]); row['proporcion_estable_ancho_le2']=float(np.average([x['proporcion_estable_ancho_le2'] for x in filas],weights=est))
                    al=[x['alarmas'] for x in filas];row['falsas_alarmas_muestras']=sum(x['falsas_alarmas_muestras'] for x in al)
                    real=sum(x['muestras_fuera_reales'] for x in al);row['tasa_falsas_alarmas']=row['falsas_alarmas_muestras']/(int(n)-real) if int(n)>real else None
                    row['omisiones_muestras']=sum(x['omisiones_muestras'] for x in al);row['tasa_omisiones']=row['omisiones_muestras']/real if real else None
                    row['indeterminadas_muestras']=sum(x['indeterminadas_muestras'] for x in al);row['episodios_reales']=sum(x['episodios_reales'] for x in al)
                    d=[v for x in al for v in x['demoras_s']];observadas=[v for v in d if v is not None]
                    row['demora_media_s']=float(np.mean(observadas)) if observadas else None;row['episodios_no_detectados']=sum(v is None for v in d)
                if metodo=='KF':
                    for i,nombre in enumerate(('innov_rtd_media_C','innov_ntc_media_C','innov_pared_media_C')): row[nombre]=float(np.mean([x['innovacion_media_C'][i] for x in filas]))
                    row['Ppp_medio_C2']=avg('Ppp_medio_C2')
                if metodo.startswith('PF'):
                    row['neff_medio']=avg('neff_medio');row['remuestreos_total']=sum(x['remuestreos'] for x in filas)
                resumen.append(row)
    with (OUT/'tabla_comparacion.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=resumen[0].keys());w.writeheader();w.writerows(resumen)
    print('Tabla única:',len(resumen),'filas ->',OUT/'tabla_comparacion.csv')


if __name__=='__main__':main()
