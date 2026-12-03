"""Audita configuración, datos y resultados emparejados de optimización."""
import json
import numpy as np
from campana import ROOT,ESCENARIOS,leer
from evaluar_optimizacion import OUT,comprobar
from estimadores import filtrar,PROB_PUERTA,VAR_AIRE_OCULTO,Q,R,P0


def main():
    assert np.isclose(PROB_PUERTA,55/7255) and np.isclose(VAR_AIRE_OCULTO,.0025+.0063613184687512465)
    assert np.array_equal(P0,np.diag([.01,.01,.01])) and np.array_equal(R,np.diag(np.array([.153,.353,.266])**2))
    assert np.array_equal(Q,np.diag(np.array([.05,.005,.01])**2))
    total=0;minimo=1.;error=0.
    for grupo,semillas in [('desarrollo',range(101,106)),('final',range(401,406))]:
        for seed in semillas:
            for caso in ESCENARIOS:
                datos=leer(ROOT/f'datos/{caso}_{seed}_mediciones.csv')
                assert len(datos)==4321 and all(float(x['t_s'])==10*i for i,x in enumerate(datos))
                assert all((x['puerta_conocida']!='')==(caso=='nominal') for x in datos)
                assert not any(k in datos[0] for k in ('T_producto_C','puerta_real','T_aire_C'))
                if caso=='perdida':assert all((x['T_RTD_C']==x['T_NTC_C']==x['T_pared_C']=='')==(21600<=float(x['t_s'])<22200) for x in datos)
                if caso=='falla':assert all(float(x['q_frio_W'])==0 for x in datos if 14400<=float(x['t_s'])<21600)
                with np.load(OUT/f'{grupo}_{caso}_{seed}.npz') as d:
                    for modelo in ('original','media_y_q'):
                        assert np.array_equal(d[f'{modelo}_200'][:,:14],d[f'{modelo}_1000'][:,:14],equal_nan=True)
                        for n in (200,1000):
                            r=d[f'{modelo}_{n}'];minimo=min(minimo,comprobar(r,n));error=max(error,float(np.max(np.abs(r[:,20]-1))))
                            reproducido=filtrar(datos[:80],n,900000+seed,modelo=modelo)
                            assert np.array_equal(r[:80],reproducido,equal_nan=True)
                            if caso=='perdida':
                                assert np.all(r[2160:2220,1]==0) and np.all(r[2160:2220,21]==0)
                                assert np.max(np.abs(np.diff(r[2160:2220,19])))<1e-7
                    if caso=='nominal':
                        for n in (200,1000):assert np.array_equal(d[f'original_{n}'],d[f'media_y_q_{n}'],equal_nan=True)
                total+=1
    for grupo in ('desarrollo','final'):
        reporte=json.loads((OUT/f'detalle_{grupo}.json').read_text(encoding='utf-8'))
        assert not reporte['fallas'] and len(reporte['filas'])==240
    print('Ejecuciones emparejadas:',total,'mínimo autovalor P:',minimo,'error máximo suma pesos:',error)
    print('Semillas, observables, puerta, datos ausentes, F/B/Q, PSD, Neff y reproducción: aprobados')


if __name__=='__main__':main()
