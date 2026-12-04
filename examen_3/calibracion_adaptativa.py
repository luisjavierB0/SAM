"""Indicadores y amplitudes predictivas causales; nunca reciben verdad."""
import numpy as np
from estimadores import H,P0,Q,R,discretizar

def matriz(r):
 a,b,c,d,e,f=r[5:11];return np.array([[a,b,c],[b,d,e],[c,e,f]])

def indicadores(datos,r200,r1000):
 n=len(datos)
 if r200.shape[0]!=n or r1000.shape[0]!=n:raise ValueError('Longitudes incompatibles')
 signed=0.;nis=1.;age=0.;out=np.zeros((n,5),float);alpha=1/60
 for k,row in enumerate(datos):
  valid=np.isfinite(r200[k,11:14]);ind=np.flatnonzero(valid)
  if valid.any():
   if k==0:pred=P0
   else:
    prev=datos[k-1];d=int(prev['puerta_conocida']) if prev['puerta_conocida']!='' else 0;F,_=discretizar(d);pred=F@matriz(r200[k-1])@F.T+Q
   h=H[valid];S=h@pred@h.T+R[np.ix_(valid,valid)];inn=r200[k,11:14][valid]
   score=float(inn@np.linalg.solve(S,inn)/len(inn));nis=(1-alpha)*nis+alpha*score
   if valid[0]:
    j=int(np.flatnonzero(ind==0)[0]);z=float(inn[j]/np.sqrt(S[j,j]));signed=(1-alpha)*signed+alpha*z
   age=0.
  else:age+=10/60
  out[k]=[abs(signed),nis,age,1-r200[k,19]/200,1-r1000[k,19]/1000]
 if not np.isfinite(out).all():raise FloatingPointError('Indicador no finito')
 return out

def amplitud(features,metodo,config,estrategia):
 f=np.asarray(features,float);idx=int(config['indice_indicador']);risk=f[:,idx];threshold=float(config['umbral_desarrollo']);pars=config['metodos'][metodo]
 if threshold<=0 or not np.isfinite(risk).all() or np.any(risk<0):raise ValueError('Riesgo invalido')
 if estrategia=='niveles':q=np.where(risk>=threshold,pars['niveles']['alto'],pars['niveles']['bajo'])
 elif estrategia=='normalizado':q=pars['normalizado']*(.5+risk/threshold)
 elif estrategia=='fijo':q=np.full(len(risk),pars['fijo'])
 elif estrategia=='posterior':q=np.zeros(len(risk))
 else:raise ValueError('Estrategia desconocida')
 if not np.isfinite(q).all() or np.any(q<0):raise ValueError('Amplitud invalida')
 return q

def ampliar(lo,hi,q):
 lo=np.asarray(lo,float);hi=np.asarray(hi,float);q=np.asarray(q,float)
 if lo.shape!=hi.shape or lo.shape!=q.shape or not np.isfinite(q).all() or np.any(q<0) or np.any(lo>hi):raise ValueError('Intervalo invalido')
 return lo-q,hi+q
