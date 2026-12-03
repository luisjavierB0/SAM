"""Pruebas de aislamiento, escenarios, Kalman y partículas."""
import csv
from pathlib import Path
import numpy as np
from scipy.linalg import expm
from estimadores import H,Q,P0,X0,discretizar,filtrar,remuestrear,percentiles

ROOT=Path(__file__).resolve().parent


def leer(ruta):
    with ruta.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))


def matriz(f):
    a,b,c,d,e,g=(float(f[k]) for k in ('P_aa','P_ap','P_aw','P_pp','P_pw','P_ww'))
    return np.array([[a,b,c],[b,d,e],[c,e,g]])


def main():
    F,B=discretizar(0);obs=np.vstack((H,H@F,H@F@F))
    valores=np.linalg.svd(obs,compute_uv=False)
    assert np.linalg.matrix_rank(obs)==3
    print('Observabilidad nominal: rango 3, singulares:',valores)
    assert np.all(np.isfinite(F)) and np.all(np.isfinite(B))
    F20,B20=discretizar(0,20.)
    assert np.allclose(F20,F@F,atol=1e-12)
    assert np.allclose(B20,(np.eye(3)+F)@B,atol=1e-12)
    assert np.array_equal(percentiles(np.array([0.,1.,2.]),np.array([.01,.98,.01])),[1.,1.])
    assert np.array_equal(percentiles(np.array([2.,0.,1.]),np.array([.2,.2,.6])),[0.,2.])
    rng=np.random.default_rng(1)
    assert np.all(remuestrear(np.array([0.,0.,1.,0.]),rng)==2)
    for caso in ('nominal','puerta_oculta','perdida','falla'):
        medidas=leer(ROOT/f'datos/{caso}_101_mediciones.csv')
        verdad=leer(ROOT/f'datos/{caso}_101_verdad.csv')
        assert len(medidas)==len(verdad)==4321
        assert not any(k in medidas[0] for k in ('T_producto_C','puerta_real','T_aire_C','T_pared_verdadera_C'))
        assert all(float(m['t_s'])==10*i for i,m in enumerate(medidas))
        assert all((m['puerta_conocida']!='')==(caso=='nominal') for m in medidas)
        if caso=='perdida':
            assert sum(m['T_RTD_C']=='' for m in medidas)==60
            assert all((m['T_RTD_C']==m['T_NTC_C']==m['T_pared_C']=='')==(21600<=float(m['t_s'])<22200) for m in medidas)
        if caso=='falla':assert all(float(m['q_frio_W'])==0 for m in medidas if 14400<=float(m['t_s'])<21600)
    for caso in ('nominal','perdida'):
        medidas=leer(ROOT/f'datos/{caso}_101_mediciones.csv')
        resultados=leer(ROOT/f'resultados/{caso}_101_estimaciones.csv')
        assert len(resultados)==len(medidas)
        pmin=1.; remuestreos=0
        for r in resultados:
            P=matriz(r);pmin=min(pmin,float(np.linalg.eigvalsh(P).min()))
            assert np.isfinite(P).all() and np.linalg.eigvalsh(P).min()>-1e-10
            assert all(np.isfinite(float(r[c])) for c in ('kf_aire_C','kf_producto_C','kf_pared_C','pf_aire_C','pf_producto_C','pf_pared_C','pf_p025_C','pf_p975_C'))
            assert abs(float(r['suma_pesos'])-1)<1e-12 and 1-1e-8<=float(r['neff'])<=200+1e-7
            assert float(r['pf_p025_C'])<=float(r['pf_p975_C'])
            assert (int(float(r['remuestreo']))==1)==(int(float(r['canales']))>0 and float(r['neff'])<100)
            remuestreos+=int(float(r['remuestreo']))
        assert remuestreos>0
        if caso=='perdida':
            for k in range(2160,2220):
                r=resultados[k];prev=resultados[k-1];m=medidas[k-1]
                assert int(float(r['canales']))==0 and int(float(r['remuestreo']))==0
                F,B=discretizar(0);u=np.array([float(m['q_frio_W']),float(m['T_amb_C'])])
                previo=np.array([float(prev[c]) for c in ('kf_aire_C','kf_producto_C','kf_pared_C')])
                actual=np.array([float(r[c]) for c in ('kf_aire_C','kf_producto_C','kf_pared_C')])
                assert np.allclose(actual,F@previo+B@u,atol=1e-10)
                assert np.allclose(matriz(r),F@matriz(prev)@F.T+Q,atol=1e-10)
                if k>2160: assert abs(float(r['neff'])-float(prev['neff']))<1e-9
        print(caso,'autovalor mínimo P:',pmin,'remuestreos:',remuestreos)
    datos=leer(ROOT/'datos/nominal_101_mediciones.csv')[:8]
    salida=filtrar(datos,n=200,semilla=7)
    for fila in datos: fila['T_producto_C']='9999';fila['puerta_real']='9999'
    assert np.array_equal(salida,filtrar(datos,n=200,semilla=7),equal_nan=True)
    for i,fila in enumerate(datos):
        if i%3!=0: fila['T_RTD_C']=''
        if i%3!=1: fila['T_NTC_C']=''
        if i%3!=2: fila['T_pared_C']=''
    parcial=filtrar(datos,n=200,semilla=7)
    assert np.all(parcial[:,1]==1) and np.isfinite(parcial[:,2:11]).all()
    # Reconstrucción independiente de la propagación de partículas sin mediciones.
    sin=leer(ROOT/'datos/nominal_101_mediciones.csv')[:4]
    for fila in sin:
        for canal in ('T_RTD_C','T_NTC_C','T_pared_C'): fila[canal]=''
    pred=filtrar(sin,n=200,semilla=19)
    rng=np.random.default_rng(19); particulas=rng.multivariate_normal(X0,P0,200)
    assert np.allclose(pred[0,14:17],particulas.mean(axis=0))
    for k in range(1,4):
        previo=sin[k-1]; puerta=int(previo['puerta_conocida'])
        F,B=discretizar(puerta);u=np.array([float(previo['q_frio_W']),float(previo['T_amb_C'])])
        particulas=particulas@F.T+B@u+rng.multivariate_normal(np.zeros(3),Q,200)
        assert np.allclose(pred[k,14:17],particulas.mean(axis=0),atol=1e-12)
    assert np.allclose(pred[:,19],200) and np.all(pred[:,-1]==0)
    print('Aislamiento de verdad, canales parciales, pérdida completa, pesos y Joseph: aprobados')


if __name__=='__main__':main()
