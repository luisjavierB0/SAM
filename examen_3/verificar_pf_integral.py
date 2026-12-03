"""Auditoria paso a paso independiente: pesos, momentos, ausencias y resampling."""
import numpy as np
from scipy.special import logsumexp
from consistencia import crear
from estimadores import X0,P0,Q,R,H,discretizar,filtrar,remuestrear
from convergencia_pf import ordenado

def main():
 data,_=crear(2101,100)
 for k,row in enumerate(data):
  if 25<=k<35:
   for c in ('T_RTD_C','T_NTC_C','T_pared_C'):row[c]=''
  elif 50<=k<65:row['T_NTC_C']=''
 n=200;seed=4477
 for mode,func in [('original',filtrar),('orden_tp',ordenado)]:
  diag=[];out=func(data,n,seed,diagnosticos=diag);rng=np.random.default_rng(seed)
  particles=rng.multivariate_normal(X0,P0,n);w=np.full(n,1/n);res=0
  for k,row in enumerate(data):
   if k:
    prev=data[k-1];F,B=discretizar(int(prev['puerta_conocida']));u=np.array([float(prev['q_frio_W']),float(prev['T_amb_C'])])
    particles=particles@F.T+B@u+rng.multivariate_normal(np.zeros(3),Q,n)
   z=np.array([float(row[c]) if row[c]!='' else np.nan for c in ('T_RTD_C','T_NTC_C','T_pared_C')]);ok=np.isfinite(z)
   if ok.any():
    dif=z[ok]-particles@H[ok].T;rw=np.diag(R)[ok]
    lw=np.log(w,where=w>0,out=np.full(n,-np.inf))-.5*np.sum(dif*dif/rw,axis=1)
    w=np.exp(lw-logsumexp(lw))
   mu=w@particles;delta=particles-mu;cov=(delta*w[:,None]).T@delta
   assert np.allclose(out[k,14:17],mu,atol=1e-12)
   assert np.isclose(diag[k]['var_tp'],cov[1,1],atol=1e-12) and np.linalg.eigvalsh(cov).min()>-1e-12
   order=np.argsort(particles[:,1]);cdf=np.cumsum(w[order]);cdf[-1]=1
   assert np.array_equal(out[k,17:19],particles[order[np.searchsorted(cdf,[.025,.975])],1])
   ess=1/(w@w);assert np.isclose(ess,out[k,19]) and np.isclose(w.sum(),1)
   if ok.any() and ess<n/2:
    if mode=='orden_tp':
     order=np.argsort(particles[:,1]);ix=order[remuestrear(w[order],rng)]
    else:ix=remuestrear(w,rng)
    particles=particles[ix];w[:]=1/n;res+=1
   else:assert out[k,21]==0
  assert res>0
  print(mode,'100 pasos; observaciones completas, parciales y ausentes; remuestreos:',res)
 # Remuestreo sistematico ordenado sigue siendo insesgado en descendientes por indice.
 weights=np.array([.01,.09,.15,.30,.45]);ordering=np.array([4,1,0,3,2]);rng=np.random.default_rng(1)
 counts=np.mean([np.bincount(ordering[remuestrear(weights[ordering],rng)],minlength=5) for _ in range(20000)],axis=0)
 assert np.max(np.abs(counts-5*weights))<.02
 print('Covarianza ponderada, cuantiles antes de remuestrear y descendientes esperados: aprobados')
if __name__=='__main__':main()
