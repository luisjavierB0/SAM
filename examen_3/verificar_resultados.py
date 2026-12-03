"""Auditoría reproducible de las 40 ejecuciones de campaña."""
import csv
from pathlib import Path
import numpy as np
from campana import OUT,ROOT,ESCENARIOS,leer
from estimadores import filtrar


def main():
    procesadas=0;min_eig=1.;max_error_pesos=0;recuento={}
    for seed in list(range(101,106))+list(range(201,206)):
        for caso in ESCENARIOS:
            m=leer(ROOT/f'datos/{caso}_{seed}_mediciones.csv')
            assert len(m)==4321 and all(float(x['t_s'])==10*i for i,x in enumerate(m))
            assert all((x['puerta_conocida']!='')==(caso=='nominal') for x in m)
            assert all((x['T_RTD_C']==x['T_NTC_C']==x['T_pared_C']=='')==(caso=='perdida' and 21600<=float(x['t_s'])<22200) for x in m)
            if caso=='falla':assert all(float(x['q_frio_W'])==0 for x in m if 14400<=float(x['t_s'])<21600)
            with np.load(OUT/f'{caso}_{seed}_estimaciones.npz') as archivo:
                for nombre,N in [('pf200',200),('pf1000',1000)]:
                    x=archivo[nombre];assert x.shape==(4321,22)
                    assert np.isfinite(x[:,[2,3,4,5,6,7,8,9,10,14,15,16,17,18,19,20,21]]).all()
                    P=np.zeros((len(x),3,3));P[:,0,0]=x[:,5];P[:,0,1]=P[:,1,0]=x[:,6];P[:,0,2]=P[:,2,0]=x[:,7]
                    P[:,1,1]=x[:,8];P[:,1,2]=P[:,2,1]=x[:,9];P[:,2,2]=x[:,10]
                    minimo=float(np.linalg.eigvalsh(P).min());min_eig=min(min_eig,minimo);assert minimo >= -1e-10
                    error=float(np.max(np.abs(x[:,20]-1)));max_error_pesos=max(max_error_pesos,error);assert error<1e-10
                    assert np.all((x[:,19]>=1-1e-8)&(x[:,19]<=N+1e-6));assert np.all(x[:,17]<=x[:,18])
                    assert np.array_equal(x[:,21].astype(bool),(x[:,1]>0)&(x[:,19]<N/2))
                    if caso=='perdida':
                        assert np.all(x[2160:2220,1]==0) and np.all(x[2160:2220,21]==0)
                        assert np.max(np.abs(np.diff(x[2160:2220,19])))<1e-7
                assert np.array_equal(archivo['pf200'][:,:14],archivo['pf1000'][:,:14],equal_nan=True)
            procesadas+=1
    m=leer(ROOT/'datos/nominal_101_mediciones.csv')[:100]
    for n in (200,1000):
        a=filtrar(m,n,123);b=filtrar(m,n,123);assert np.array_equal(a,b,equal_nan=True)
        tiempos={'kf_ns':0,'pf_ns':0};c=filtrar(m,n,123,tiempos=tiempos)
        assert np.array_equal(a,c,equal_nan=True) and all(v>0 for v in tiempos.values())
    print('Ejecuciones verificadas:',procesadas,'autovalor mínimo P:',min_eig,'error máximo de suma de pesos:',max_error_pesos)
    print('Escenarios, observaciones compartidas, ausencia, Neff, remuestreo, PSD y reproducibilidad: aprobados')


if __name__=='__main__':main()
