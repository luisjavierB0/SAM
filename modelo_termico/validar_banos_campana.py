"""Validación independiente de los baños en las 800 realizaciones de prueba."""
import csv
import random
import numpy as np
from calibracion import CAL, VAL, ajustar, evaluar, registrar_banos
from instrumentacion import sortear_parametros
from campana import SALIDA, guardar_csv


def main():
    filas=[]
    for semilla in range(710000,710800):
        p=sortear_parametros(semilla+2000000)
        coef=ajustar(registrar_banos(p,CAL,random.Random(semilla+3000000)))
        datos=registrar_banos(p,VAL,random.Random(semilla+5000000))
        resultado=evaluar(datos,coef)
        for sensor in ('RTD','NTC'):
            for estado in ('nominal','calibrado'):
                filas.append({'semilla':semilla,'sensor':sensor,'estado':estado,**resultado[sensor][estado]})
    guardar_csv(SALIDA/'validacion_banos_800.csv',filas)
    for sensor in ('RTD','NTC'):
        for estado in ('nominal','calibrado'):
            v=[x for x in filas if x['sensor']==sensor and x['estado']==estado]
            # Cada trayectoria aporta el mismo número de muestras; combinar RMSE al cuadrado.
            print(sensor,estado,'sesgo',np.mean([x['sesgo_C'] for x in v]),'RMSE',np.sqrt(np.mean([x['rmse_C']**2 for x in v])),
                  'error_abs_max',max(x['error_absoluto_max_C'] for x in v))


if __name__=='__main__': main()
