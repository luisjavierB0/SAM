"""Auditoria reproducible: orden en remuestreo sistematico, solo desarrollo."""
import csv
import json
from pathlib import Path
import numpy as np
import estimadores as e
from consistencia import crear
from campana import leer, ROOT

OUT=ROOT/'resultados'/'auditoria_matematica'
original=e.remuestrear

def aleatorio(pesos,rng):
    orden=rng.permutation(len(pesos))
    return orden[original(pesos[orden],rng)]

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    filas=[]
    for tipo in ('gaussiano','nominal','puerta_oculta'):
      for seed in range(101,106):
        if tipo=='gaussiano':
            m,v=crear(seed,4321);tp=v[:,1]
        else:
            m=leer(ROOT/f'datos/{tipo}_{seed}_mediciones.csv')
            v=leer(ROOT/f'datos/{tipo}_{seed}_verdad.csv')
            tp=np.array([float(x['T_producto_C']) for x in v])
        for n in (200,1000):
          for modo in ('original','orden_aleatorio'):
            e.remuestrear=original if modo=='original' else aleatorio
            diag=[]; r=e.filtrar(m,n=n,semilla=5000+seed,diagnosticos=diag)
            var=np.array([x['var_tp'] for x in diag]);anc=np.array([x['ancestros_despues'] for x in diag])
            assert np.allclose(r[:,20],1) and np.all((r[:,19]>=1-1e-8)&(r[:,19]<=n+1e-8))
            for nombre,sl in [('inicio',slice(0,61)),('medio',slice(600,1200)),('final',slice(3721,4321)),('total',slice(None))]:
              err=r[sl,15]-tp[sl];lo=r[sl,17];hi=r[sl,18]
              filas.append(dict(tipo=tipo,semilla=seed,n=n,modo=modo,tramo=nombre,rmse=float(np.sqrt(np.mean(err**2))),cobertura=float(np.mean((lo<=tp[sl])&(tp[sl]<=hi))),ancho=float(np.mean(hi-lo)),var_pf=float(var[sl].mean()),var_kf=float(r[sl,8].mean()),error_media_pf_kf=float(np.sqrt(np.mean((r[sl,15]-r[sl,3])**2))),neff=float(r[sl,19].mean()),remuestreos=int(r[sl,-1].sum()),ancestros=float(anc[sl].mean())))
            print(tipo,seed,n,modo,flush=True)
    e.remuestrear=original
    with (OUT/'comparacion.csv').open('w',newline='',encoding='utf-8') as f:
      w=csv.DictWriter(f,fieldnames=filas[0]);w.writeheader();w.writerows(filas)

if __name__=='__main__':main()
