"""Tabla de cierre y comparación con campaña previa, por trayectoria."""
import csv
import json
from pathlib import Path
import numpy as np
from cierre_independiente import OUT,ROOT


def main():
    filas=[]
    for grupo in ('desarrollo','final'):
        resumen=json.loads((OUT/f'resumen_{grupo}.json').read_text(encoding='utf-8'))
        for r in resumen:r['fallas_numericas']=0
        filas.extend(resumen)
    columnas=list(dict.fromkeys(k for r in filas for k in r))
    with (OUT/'tabla_cierre.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=columnas);w.writeheader();w.writerows(filas)
    anteriores=json.loads((ROOT/'resultados'/'campana'/'detalle_desarrollo.json').read_text(encoding='utf-8'))['resultados']
    nuevos=json.loads((OUT/'detalle_desarrollo.json').read_text(encoding='utf-8'))['filas']
    comparacion=[]
    for caso in ('nominal','puerta_oculta','perdida','falla'):
        for metodo in ('KF','PF200','PF1000'):
            a=[x for x in anteriores if x['escenario']==caso and x['metodo']==metodo]
            b=[x for x in nuevos if x['escenario']==caso and x['metodo']==metodo and x['segmento']=='global']
            assert len(a)==len(b)==5
            comparacion.append({'escenario':caso,'metodo':metodo,
                'antes_cobertura_media':float(np.mean([x['cobertura95'] for x in a])),
                'despues_cobertura_media':float(np.mean([x['cobertura95'] for x in b])),
                'antes_ancho_medio_C':float(np.mean([x['ancho95_C'] for x in a])),
                'despues_ancho_medio_C':float(np.mean([x['ancho95_C'] for x in b])),
                'antes_rmse_medio_C':float(np.mean([x['rmse_C'] for x in a])),
                'despues_rmse_medio_C':float(np.mean([x['rmse_C'] for x in b]))})
    with (OUT/'antes_despues_desarrollo.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=comparacion[0]);w.writeheader();w.writerows(comparacion)
    print('Tabla por segmentos:',len(filas),'filas; comparación anterior/posterior:',len(comparacion),'filas')


if __name__=='__main__':main()
