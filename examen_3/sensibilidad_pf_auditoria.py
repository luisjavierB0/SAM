"""Sensibilidad diagnostica a la movilidad de Tp; no cambia la configuracion."""
import numpy as np
import estimadores as e
import consistencia as c
for factor in (1,100):
    q=e.Q.copy();q[1,1]*=factor;e.Q=q;c.Q=q
    m,_=c.crear(101,4321)
    for n in (200,1000):
        d=[];r=e.filtrar(m,n,5101,diagnosticos=d)
        v=np.array([x['var_tp'] for x in d]); print(factor,n,'var_pf/kf=',np.mean(v/r[:,8]),'neff=',np.mean(r[:,19]),'remuestreos=',int(r[:,-1].sum()),flush=True)
