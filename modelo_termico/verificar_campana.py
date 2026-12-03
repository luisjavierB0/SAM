"""Comprobaciones de escenarios, parámetros y convergencia numérica."""
import csv
import json
import numpy as np
from campana import BASE, SALIDA, preparar, simular, estadisticas


def main():
    semillas=[710000,710001]
    p,a,puertas,inst,coef,ruidos=preparar(semillas)
    p2,a2,puertas2,inst2,coef2,ruidos2=preparar(semillas)
    assert np.array_equal(p,p2) and np.array_equal(a,a2) and puertas==puertas2 and inst==inst2
    assert np.array_equal(coef,coef2) and np.array_equal(ruidos,ruidos2)
    assert np.all((p/BASE>=.9)&(p/BASE<=1.1)) and np.all((a>=23)&(a<=27))
    for eventos in puertas:
        assert all(20 <= b-a <= 90 for a,b in eventos)
        assert all(b<=c for (_,b),(c,_) in zip(eventos,eventos[1:]))
    print('Ejecutando integración de 1 s y 0,5 s para dos semillas',flush=True)
    uno=simular(semillas,dt=1)
    medio=simular(semillas,dt=.5,registrar=False)
    dif=np.max(np.abs(uno['maximo']-medio['maximo']),axis=1)
    print('Diferencia máxima en la máxima Tp por escenario, °C:',dif,flush=True)
    assert np.max(dif)<.03
    assert np.all(np.isfinite(uno['maximo'])) and not uno['saturaciones'].any()
    assert np.all(uno['fuera']>=0)
    assert np.array_equal(uno['errores'][0,0],uno['errores'][3,0])
    assert np.array_equal(uno['pared_error'][0],uno['pared_error'][3])
    assert not np.array_equal(uno['errores'][0,1],uno['errores'][3,1])
    limites=np.array([[[-1,1],[-1,1],[-1,1]]]*4)
    met=estadisticas(uno,limites)
    assert met['nominal']['RTD_estable']['proporcion_ancho_le_2']==1
    assert met['nominal']['NTC_estable']['ancho_95_C']==2
    assert all(0 <= met[s][f'{c}_estable']['cobertura'] <= 1 for s in ('nominal','falla') for c in ('RTD','NTC'))
    with (SALIDA/'trayectorias_resumen.csv').open(newline='',encoding='utf-8') as f: filas=list(csv.DictReader(f))
    assert len(filas)==3200
    for i in range(800):
        x=filas[4*i:4*i+4]; assert len(set(a['semilla'] for a in x))==1
        assert x[0]['max_tp_C']==x[3]['max_tp_C'] and x[0]['tiempo_fuera_s']==x[3]['tiempo_fuera_s']
    with (SALIDA/'limites_fijados_desarrollo.json').open(encoding='utf-8') as f: limites_guardados=json.load(f)
    assert limites_guardados['semillas_desarrollo']==[610000,610099]
    print('Parámetros, semillas, puertas, emparejamiento, intervalos y CSV: aprobados')


if __name__=='__main__': main()
