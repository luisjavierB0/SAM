"""Comparación P0 únicamente con la semilla de desarrollo 101."""
import csv
from pathlib import Path
import numpy as np
import estimadores as e

ROOT=Path(__file__).resolve().parent


def leer(p):
    with p.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))


def main():
    for varianza in (1.,.01,0.):
        e.P0[:]=np.diag([varianza]*3)
        for caso in ('nominal','perdida'):
            dat=leer(ROOT/f'datos/{caso}_101_mediciones.csv')
            for n in (200,1000):
                # El filtrado recibe únicamente dat; tp se emplea al terminar.
                r=e.filtrar(dat,n);kf=r[:,3];pf=r[:,15]
                tp=np.array([float(x['T_producto_C']) for x in leer(ROOT/f'datos/{caso}_101_verdad.csv')])
                print('P0',varianza,caso,'N',n,'KF RMSE',np.sqrt(np.mean((kf-tp)**2)),
                      'PF RMSE',np.sqrt(np.mean((pf-tp)**2)),
                      'PF cov',np.mean((r[:,17]<=tp)&(tp<=r[:,18])),
                      'ancho',np.mean(r[:,18]-r[:,17]),flush=True)


if __name__=='__main__':main()
