"""Verifica las 40 ejecuciones corregidas, incluidas semillas independientes."""
import json
import numpy as np
from campana import ROOT,ESCENARIOS,leer
from cierre_independiente import OUT
from estimadores import filtrar


def main():
    minimo=1.;error=0.;cuenta=0
    for grupo,seeds in [('desarrollo',range(101,106)),('final',range(301,306))]:
        detalle=json.loads((OUT/f'detalle_{grupo}.json').read_text(encoding='utf-8'))
        assert not detalle['fallas']
        for seed in seeds:
            for caso in ESCENARIOS:
                m=leer(ROOT/f'datos/{caso}_{seed}_mediciones.csv')
                assert len(m)==4321 and all(float(x['t_s'])==10*i for i,x in enumerate(m))
                assert all((x['puerta_conocida']!='')==(caso=='nominal') for x in m)
                assert all((x['T_RTD_C']==x['T_NTC_C']==x['T_pared_C']=='')==(caso=='perdida' and 21600<=float(x['t_s'])<22200) for x in m)
                if caso=='falla':assert all(float(x['q_frio_W'])==0 for x in m if 14400<=float(x['t_s'])<21600)
                assert not any(k in m[0] for k in ('T_producto_C','puerta_real','T_aire_C'))
                with np.load(OUT/f'{caso}_{seed}_estimaciones.npz') as d:
                    assert np.array_equal(d['pf200'][:,:14],d['pf1000'][:,:14],equal_nan=True)
                    for nombre,n in [('pf200',200),('pf1000',1000)]:
                        a=d[nombre];assert a.shape==(4321,22)
                        assert np.isfinite(a[:,[2,3,4,5,6,7,8,9,10,14,15,16,17,18,19,20,21]]).all()
                        p=np.zeros((len(a),3,3));p[:,0,0]=a[:,5];p[:,0,1]=p[:,1,0]=a[:,6];p[:,0,2]=p[:,2,0]=a[:,7]
                        p[:,1,1]=a[:,8];p[:,1,2]=p[:,2,1]=a[:,9];p[:,2,2]=a[:,10]
                        minimo=min(minimo,float(np.linalg.eigvalsh(p).min()));assert minimo>=-1e-10
                        error=max(error,float(np.max(np.abs(a[:,20]-1))));assert error<1e-10
                        assert np.all(a[:,17]<=a[:,18]) and np.all((a[:,19]>=1-1e-8)&(a[:,19]<=n+1e-6))
                        assert np.array_equal(a[:,21].astype(bool),(a[:,1]>0)&(a[:,19]<n/2))
                        if caso=='perdida':
                            assert np.all(a[2160:2220,1]==0) and np.all(a[2160:2220,21]==0)
                            assert np.max(np.abs(np.diff(a[2160:2220,19])))<1e-7
                        nuevo=filtrar(m[:80],n=n,semilla=900000+seed)
                        assert np.array_equal(nuevo,a[:80],equal_nan=True)
                cuenta+=1
    print('Ejecuciones:',cuenta,'mínimo autovalor P:',minimo,'error máximo suma pesos:',error)
    print('Semillas, modos, ausencia, intervalos, PSD, remuestreo y reproducción: aprobados')


if __name__=='__main__':main()
