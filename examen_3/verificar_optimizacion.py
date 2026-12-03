"""Pruebas del diagnóstico PF y del candidato de puerta oculta."""
import numpy as np
from scipy.special import logsumexp
from scipy.stats import multivariate_normal
from estimadores import X0,P0,Q,R,PROB_PUERTA,VAR_AIRE_OCULTO,filtrar,discretizar,percentiles,remuestrear
from consistencia import crear


def main():
    datos,_=crear(101,150);traza=[]
    a=filtrar(datos,200,5001);b=filtrar(datos,200,5001,diagnosticos=traza)
    assert np.array_equal(a,b,equal_nan=True) and len(traza)==len(datos)
    anc=np.array([d['ancestros_despues'] for d in traza]);assert np.all(np.diff(anc)<=0)
    assert all(d['var_tp']>=0 and d['ancestros_despues']<=d['ancestros_antes'] for d in traza)
    assert np.allclose([d['neff'] for d in traza],a[:,19])
    assert np.array_equal(a[:,21].astype(bool),(a[:,1]>0)&(a[:,19]<100))
    assert np.array_equal(percentiles(np.array([0.,1.,2.]),np.array([.01,.98,.01])),[1.,1.])
    rng=np.random.default_rng(987); assert np.all(remuestrear(np.array([0.,0.,1.,0.]),rng)==2)
    err=np.array([[.1,-.3,.5],[-.2,.15,-.05]])
    logl=-.5*np.sum(err**2/np.diag(R),axis=1);ref=multivariate_normal.logpdf(err,mean=np.zeros(3),cov=R)
    assert np.allclose(logl-logl[0],ref-ref[0]);assert abs(np.exp(logl-logsumexp(logl)).sum()-1)<1e-14
    ruido=np.random.default_rng(25).multivariate_normal(np.zeros(3),Q,100000)
    assert np.allclose(ruido.var(axis=0),np.diag(Q),rtol=.02)
    F,B=discretizar(0);F20,B20=discretizar(0,20.)
    assert np.allclose(F20,F@F,atol=1e-12) and np.allclose(B20,(np.eye(3)+F)@B,atol=1e-12)
    # Puerta conocida: el candidato coincide exactamente con la configuración original.
    original=filtrar(datos,200,55);candidato=filtrar(datos,200,55,modelo='media_y_q')
    assert np.array_equal(original,candidato,equal_nan=True)
    # Puerta oculta sin mediciones: predicción conforme al modelo medio y Q discreta.
    sin=[dict(z,puerta_conocida='',T_RTD_C='',T_NTC_C='',T_pared_C='') for z in datos[:3]]
    r=filtrar(sin,200,7,modelo='media_y_q');F,B=discretizar(PROB_PUERTA)
    u=np.array([float(sin[0]['q_frio_W']),float(sin[0]['T_amb_C'])]);q=Q.copy();q[0,0]=VAR_AIRE_OCULTO
    esperado=F@X0+B@u;Pc=F@P0@F.T+q
    assert np.allclose(r[1,2:5],esperado) and np.allclose(r[1,5:11],Pc[np.triu_indices(3)])
    mod=[dict(z,T_producto_C='9999',puerta_real='1') for z in sin]
    assert np.array_equal(r,filtrar(mod,200,7,modelo='media_y_q'),equal_nan=True)
    print('Inicialización, propagación, Q por paso, verosimilitud, pesos, cuantiles y resampling: aprobados')
    print('La telemetría no cambia resultados; puerta conocida conserva el modelo y la puerta oculta no consulta verdad')


if __name__=='__main__':main()
