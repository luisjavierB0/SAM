"""Comparacion de lote con ejecucion individual y pruebas de calibracion."""
from pathlib import Path
import numpy as np
import importlib.util,sys
from intervalos_predictivos import ajuste,ampliar
from filtrar_balance_intervalos import batch_mediciones
P=Path(__file__).resolve().parent/'resultados'/'balance_intervalos'
modelo=Path(__file__).resolve().parent.parent/'modelo_termico'
sys.path.insert(0,str(modelo))
spec=importlib.util.spec_from_file_location('campana_e2_verificacion',modelo/'campana.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);simular=mod.simular
def main():
 assert np.isclose(ajuste([np.array([0.,0.,0.,10.]),np.array([5.])],.3),0.)
 assert np.isclose(ajuste([np.array([0.,0.,0.,10.]),np.array([5.])],.5),5.)
 a=np.array([0.,1.,9.]);b=np.array([3.,4.]);base=ajuste([a,b],.7)
 assert np.isclose(base,ajuste([b,a],.7)) and np.isclose(base,ajuste([np.repeat(a,4),b],.7))
 lo,hi=ampliar(np.array([0.,1.]),np.array([1.,2.]),.6)
 assert np.allclose(lo,[-.6,.4]) and np.allclose(hi,[1.6,2.6]) and np.all(hi-lo>2.)
 for value in (-1.,float('nan')):
  try:ampliar([0.],[1.],value)
  except ValueError:pass
  else:raise AssertionError('Amplificacion invalida aceptada')
 with np.load(P/'gemelo_calibracion.npz') as f:
  d={k:f[k] for k in f.files};seed=int(d['semillas'][0]);assert seed==460001
 single=simular([seed],traza=True)
 for name in ('estados','potencias'):
  assert np.allclose(d[name][:,0],single[name][:,0],rtol=0,atol=1e-9),name
 for name in ('puertas_muestra','ambiente'):
  assert np.array_equal(d[name][0],single[name][0]),name
 assert np.allclose(d['errores'][:,:,0],single['errores'][:,:,0],atol=1e-6)
 assert np.allclose(d['pared_error'][:,0],single['pared_error'][:,0],atol=1e-6)
 before=batch_mediciones(d,0,'puerta_oculta');d['estados'][0,0,:,1]+=1000.
 after=batch_mediciones(d,0,'puerta_oculta');assert before==after
 assert not any(k in before[0] for k in ('T_producto_C','puerta_real'))

 print('Cuantil ponderado por trayectoria, limites sin recorte y equivalencia lote/individual: aprobados')
if __name__=='__main__':main()
