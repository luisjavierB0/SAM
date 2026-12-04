"""Variantes bootstrap para diagnostico; baseline de estimadores intacto."""
import inspect
from functools import lru_cache
import numpy as np
import estimadores as original

def remuestreo(pesos,rng,metodo):
 n=len(pesos);p=np.asarray(pesos,float);p=p/p.sum()
 if metodo=='sistematico':return original.remuestrear(p,rng)
 if metodo=='estratificado':
  c=np.cumsum(p);c[-1]=1.;return np.searchsorted(c,(np.arange(n)+rng.random(n))/n,side='right')
 if metodo not in ('residual','residual_estratificado'):raise ValueError('Remuestreo desconocido')
 exact=n*p;counts=np.floor(exact).astype(int);remaining=n-int(counts.sum())
 if remaining<0:raise FloatingPointError('Conteo residual invalido')
 fixed=np.repeat(np.arange(n),counts)
 if not remaining:return fixed
 residual=np.maximum(exact-counts,0.);residual/=residual.sum()
 if metodo=='residual':random_part=rng.choice(n,size=remaining,p=residual)
 else:
  c=np.cumsum(residual);c[-1]=1.
  random_part=np.searchsorted(c,(np.arange(remaining)+rng.random(remaining))/remaining,side='right')
 result=np.concatenate((fixed,random_part));assert len(result)==n
 return result

@lru_cache(maxsize=None)
def construir(metodo,umbral):
 if metodo not in ('sistematico','estratificado','residual','residual_estratificado') or umbral not in (.25,.5,.75):raise ValueError('Configuracion invalida')
 if metodo=='sistematico' and umbral==.5:return original.filtrar
 src=inspect.getsource(original.filtrar)
 assert src.count('neff<n/2')==1 and src.count('indices=remuestrear(pesos,rng)')==1
 src=src.replace('def filtrar(', 'def filtrar_experimental(').replace('neff<n/2',f'neff<n*{umbral}').replace('indices=remuestrear(pesos,rng)','indices=remuestreo_experimental(pesos,rng)')
 ns=original.__dict__.copy();ns['remuestreo_experimental']=lambda pesos,rng:remuestreo(pesos,rng,metodo)
 exec(src,ns)
 return ns['filtrar_experimental']
