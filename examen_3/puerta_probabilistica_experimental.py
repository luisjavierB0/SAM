"""Clasificacion causal aproximada de puerta; experimento, no configuracion final."""
import inspect
from functools import lru_cache
import numpy as np
import estimadores as e

@lru_cache(maxsize=2)
def extremos():return e.discretizar(0),e.discretizar(1)

def mixto(p,dt=10.):
 if dt!=10:raise ValueError('Paso distinto de 10 s')
 (f0,b0),(f1,b1)=extremos()
 return (1-p)*f0+p*f1,(1-p)*b0+p*b1

def clasificar(datos):
 x=e.X0.copy();P=e.P0.copy();p=e.PROB_PUERTA;out=[];probs=[];prev_z=None
 # Aprox. Markov a partir de la espera media y la duracion media de la separata.
 p_abrir=1-np.exp(-10/7200);p_seguir=np.exp(-10/55)
 for k,row in enumerate(datos):
  z=np.array([float(row[c]) if row[c]!='' else np.nan for c in ('T_RTD_C','T_NTC_C','T_pared_C')]);valid=np.isfinite(z)
  posterior=p
  if k:
   before=datos[k-1];u=np.array([float(before['q_frio_W']),float(before['T_amb_C'])]);(F0,B0),(F1,B1)=extremos()
   x0=F0@x+B0@u;x1=F1@x+B1@u
   air=valid[:2]&np.isfinite(prev_z[:2])
   if air.any():
    indices=np.flatnonzero(air);diff=z[indices]-prev_z[indices];rv=2*np.diag(e.R)[indices]
    l0=-.5*np.sum((diff-(x0[0]-x[0]))**2/rv);l1=-.5*np.sum((diff-(x1[0]-x[0]))**2/rv)
    prior=np.clip(p,1e-12,1-1e-12);a=np.log(prior)+l1;b=np.log1p(-prior)+l0
    posterior=float(np.exp(a-np.logaddexp(a,b)))
   F,B=mixto(p);x=F@x+B@u;P=F@P@F.T+e.Q
  if valid.any():
   H=e.H[valid];R=e.R[np.ix_(valid,valid)];err=z[valid]-H@x;S=H@P@H.T+R;K=np.linalg.solve(S,H@P).T
   x=x+K@err;J=np.eye(3)-K@H;P=J@P@J.T+K@R@K.T;P=(P+P.T)/2
  if row['puerta_conocida']!='':p=float(row['puerta_conocida'])
  else:p=posterior*p_seguir+(1-posterior)*p_abrir
  out.append(dict(row,puerta_conocida=str(p)));probs.append(p);prev_z=z
 return out,np.array(probs)

@lru_cache(maxsize=1)
def filtrar_mixto():
 src=inspect.getsource(e.filtrar);assert src.count("int(anterior['puerta_conocida'])")==1 and src.count('F,B=discretizar(puerta,dt)')==1
 src=src.replace('def filtrar(', 'def filtrar_mixto(').replace("int(anterior['puerta_conocida'])","float(anterior['puerta_conocida'])").replace('F,B=discretizar(puerta,dt)','F,B=mixto(puerta,dt)')
 ns=e.__dict__.copy();ns['mixto']=mixto;exec(src,ns);return ns['filtrar_mixto']
