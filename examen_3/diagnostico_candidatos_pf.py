"""Candidatos físicos de puerta oculta: KF y partículas solo con desarrollo."""
import csv
import json
import numpy as np
from campana import ROOT,leer,estable
from estimadores import filtrar
from diagnostico_proceso import CANDIDATOS

OUT=ROOT/'resultados'/'optimizacion';OUT.mkdir(exist_ok=True)


def main():
    filas=[]
    for seed in range(101,106):
        caso='puerta_oculta';datos=leer(ROOT/f'datos/{caso}_{seed}_mediciones.csv')
        ejecuciones={}
        with np.load(ROOT/f'resultados/cierre/{caso}_{seed}_estimaciones.npz') as f: ejecuciones['original']={200:f['pf200'].copy(),1000:f['pf1000'].copy()}
        for candidato in CANDIDATOS[1:]:
            ejecuciones[candidato]={}
            for n in (200,1000):
                tiempo={'kf_ns':0,'pf_ns':0};r=filtrar(datos,n,900000+seed,tiempos=tiempo,modelo=candidato)
                ejecuciones[candidato][n]=(r,tiempo)
            np.savez_compressed(OUT/f'candidato_{candidato}_{seed}.npz',pf200=ejecuciones[candidato][200][0],pf1000=ejecuciones[candidato][1000][0])
        # La verdad sólo se emplea tras generar y guardar las estimaciones.
        verdad=leer(ROOT/f'datos/{caso}_{seed}_verdad.csv');tp=np.array([float(x['T_producto_C']) for x in verdad]);t=np.array([float(x['t_s']) for x in verdad])
        with (ROOT/f'datos/{caso}_{seed}_parametros_verdad.json').open(encoding='utf-8') as f:eventos=json.load(f)['eventos_puerta']
        est=estable(t,eventos)
        for candidato in CANDIDATOS:
            for n in (200,1000):
                item=ejecuciones[candidato][n]
                if candidato=='original':r=item;tiempo=None
                else:r,tiempo=item
                err=r[:,15]-tp;lo=r[:,17];hi=r[:,18];cub=(lo<=tp)&(tp<=hi)
                filas.append({'semilla':seed,'escenario':caso,'candidato':candidato,'metodo':f'PF{n}',
                    'rmse_C':float(np.sqrt(np.mean(err**2))),'sesgo_C':float(err.mean()),'ancho95_C':float((hi-lo).mean()),
                    'cobertura':float(cub.mean()),'cobertura_estable':float(cub[est].mean()),
                    'ancho_estable_C':float((hi[est]-lo[est]).mean()),'neff_medio':float(r[:,19].mean()),
                    'remuestreos':int(r[:,21].sum()),'tiempo_us_muestra':None if tiempo is None else tiempo['pf_ns']/len(r)/1000})
        print(seed,'puerta_oculta: candidatos terminados',flush=True)
    with (OUT/'candidatos_pf_puerta_oculta.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=filas[0]);w.writeheader();w.writerows(filas)


if __name__=='__main__':main()
