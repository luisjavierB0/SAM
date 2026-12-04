import numpy as np
import random
from comparacion_controlada import OUT,paired
with np.load(OUT/'gemelo_fijo.npz') as f:d={k:f[k] for k in f.files}
with np.load(OUT/'gemelo_variable.npz') as f:v={k:f[k] for k in f.files}
base=np.array([6000,60000,30000,8,3,.8,.15,12.])
for i,seed in enumerate(range(1701,1706)):
 rng=random.Random(seed)
 assert np.array_equal(v['parametros'][i],base*np.array([rng.uniform(.9,1.1) for _ in base]))
 assert np.array_equal(d['parametros'][i],base)
for case in ('nominal','puerta_oculta','perdida','falla'):
 b,t=paired(d,0,case,'B_fijo_modo_oficial',1701);c,u=paired(d,0,case,'C_sesgos',1701)
 assert t==u
 for key in ('q_frio_W','T_amb_C','puerta_conocida'):assert [x[key] for x in b]==[x[key] for x in c]
 for col in ('T_RTD_C','T_NTC_C','T_pared_C'):
  delta=np.array([float(y[col])-float(x[col]) for x,y in zip(b,c) if x[col]!=''])
  assert np.ptp(delta)<1e-12 and abs(delta[0])<=.3
 assert np.array_equal(d['puertas_muestra'],v['puertas_muestra']) and np.array_equal(d['ambiente'],v['ambiente'])
print('Emparejamiento de ruido, sesgo fijo, entrada, mascara y puertas: aprobado')
