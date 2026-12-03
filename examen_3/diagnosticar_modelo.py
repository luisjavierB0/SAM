"""Diagnóstico con verdad solo de desarrollo: residuo nominal de proceso."""
import csv
from pathlib import Path
import numpy as np
from estimadores import discretizar,Q

ROOT=Path(__file__).resolve().parent


def leer(p):
    with p.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))


def main():
    for caso in ('nominal','perdida'):
        m=leer(ROOT/f'datos/{caso}_101_mediciones.csv');v=leer(ROOT/f'datos/{caso}_101_verdad.csv');e=[]
        for i in range(1,len(v)):
            x=np.array([float(v[i-1][k]) for k in ('T_aire_C','T_producto_C','T_pared_C')])
            xn=np.array([float(v[i][k]) for k in ('T_aire_C','T_producto_C','T_pared_C')])
            mm=m[i-1];d=int(mm['puerta_conocida']) if mm['puerta_conocida'] else 0;F,B=discretizar(d)
            e.append(xn-F@x-B@np.array([float(mm['q_frio_W']),float(mm['T_amb_C'])]))
        e=np.array(e)
        print(caso,'w diagnostico mean',e.mean(axis=0),'std',e.std(axis=0),'Q sigmas',np.sqrt(np.diag(Q)),
              'w lag-1',[float(np.corrcoef(e[:-1,i],e[1:,i])[0,1]) for i in range(3)])


if __name__=='__main__':main()
