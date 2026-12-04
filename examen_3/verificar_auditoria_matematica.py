"""Comprobacion paso a paso independiente del PF frente a sus ecuaciones."""
import numpy as np
from scipy.special import logsumexp
from consistencia import crear
from estimadores import X0,P0,Q,R,H,discretizar,filtrar,remuestrear

def main():
    rows,_=crear(101,40); seed=2387;n=200
    salida=filtrar(rows,n,seed);rng=np.random.default_rng(seed)
    x=rng.multivariate_normal(X0,P0,n);w=np.ones(n)/n;res=0
    for k,row in enumerate(rows):
        if k:
            prev=rows[k-1];F,B=discretizar(int(prev['puerta_conocida']))
            x=x@F.T+B@np.array([float(prev['q_frio_W']),float(prev['T_amb_C'])])+rng.multivariate_normal(np.zeros(3),Q,n)
        z=np.array([float(row[c]) for c in ('T_RTD_C','T_NTC_C','T_pared_C')])
        dif=z-x@H.T
        lw=np.log(w,where=w>0,out=np.full(n,-np.inf))-.5*np.einsum('ij,j,ij->i',dif,1/np.diag(R),dif)
        w=np.exp(lw-logsumexp(lw));mu=w@x;neff=1/(w@w)
        ix=np.argsort(x[:,1]);cs=np.cumsum(w[ix]);cs[-1]=1
        q=x[ix[np.searchsorted(cs,[.025,.975],side='left')],1]
        assert np.allclose(salida[k,14:17],mu) and np.allclose(salida[k,17:19],q)
        assert np.isclose(salida[k,19],neff) and np.isclose(salida[k,20],1)
        re=neff<n/2
        assert salida[k,21]==re
        if re:
            indices=remuestrear(w,rng);x=x[indices];w[:]=1/n;res+=1
    assert res>0
    # El numero esperado de descendientes es n*w para cada particula.
    weights=np.array([.01,.09,.15,.30,.45]);rng=np.random.default_rng(101)
    counts=np.mean([np.bincount(remuestrear(weights,rng),minlength=5) for _ in range(20000)],axis=0)
    assert np.max(np.abs(counts-len(weights)*weights))<.02
    print('40 pasos: propagacion, pesos, media, cuantiles antes de remuestreo y Neff correctos; remuestreos:',res)
    print('Remuestreo sistematico: descendientes medios',counts,'esperados',len(weights)*weights)
if __name__=='__main__':main()
