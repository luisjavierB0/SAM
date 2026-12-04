"""Calibracion externa aditiva de intervalos, sin acceso a verdad en inferencia."""
import numpy as np

def ajuste(scores,prob):
 if not 0<prob<1 or not scores:raise ValueError('Datos o objetivo invalido')
 arrays=[np.sort(np.asarray(x,float)) for x in scores]
 if any(len(x)==0 or not np.isfinite(x).all() or np.any(x<0) for x in arrays):raise ValueError('Scores invalidos')
 low=0.;high=max(x[-1] for x in arrays)
 for _ in range(60):
  mid=(low+high)/2;cdf=np.mean([np.searchsorted(x,mid,side='right')/len(x) for x in arrays])
  if cdf>=prob:high=mid
  else:low=mid
 return float(high)

def ampliar(lo,hi,q):
 lo=np.asarray(lo,float);hi=np.asarray(hi,float)
 if lo.shape!=hi.shape or np.any(lo>hi) or not np.isfinite(q) or q<0:raise ValueError('Intervalo o ampliacion invalida')
 return lo-q,hi+q
