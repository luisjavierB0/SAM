"""Validaciones de intervalos, alarmas, estabilidad y pesos de campaña."""
import json
import numpy as np
from pathlib import Path
from campana import alarmas,estable,metricas


def main():
    t=np.arange(0,2001,10);mask=estable(t,[(100.,130.),(900.,930.)])
    assert not mask[60] and mask[73] and not mask[92] and mask[153]
    verdad=np.array([-25.,-16.,-14.,-14.,-25.,-51.,-51.])
    lo=np.array([-26.,-14.,-16.,-14.,-26.,-49.,-52.]);hi=np.array([-24.,-13.,-14.,-13.,-24.,-48.,-51.])
    a=alarmas(verdad,lo,hi)
    assert a['falsas_alarmas_muestras']==1 and a['omisiones_muestras']==1
    assert a['episodios_reales']==2 and a['demoras_s']==[10,10]
    assert a['indeterminadas_muestras']==1
    a=alarmas(np.array([-25.,-25.]),np.array([-26.,-26.]),np.array([-24.,-24.]))
    assert a['episodios_reales']==0 and not a['demoras_s']
    estim={'media':np.array([0.,0.]),'lo':np.array([-1.,-2.]),'hi':np.array([1.,2.])}
    m=metricas('test',estim,np.array([0.,0.]),np.array([True,True]),0)
    assert m['cobertura95']==1 and m['proporcion_estable_ancho_le2']==.5
    root=Path(__file__).resolve().parent/'resultados'
    antes=json.loads((root/'consistencia_p0_anterior.json').read_text(encoding='utf-8'))
    nuevo=json.loads((root/'consistencia_gaussiana.json').read_text(encoding='utf-8'))
    assert nuevo['5000']['rmse_diferencia'] < nuevo['1000']['rmse_diferencia'] < nuevo['200']['rmse_diferencia']
    assert nuevo['5000']['razon_ancho'] > .85 and nuevo['5000']['z_rms'] < .3
    assert antes['200']['razon_ancho'] < nuevo['200']['razon_ancho']
    print('Estabilidad por eventos, intervalos, alarmas y convergencia comparativa: aprobadas')
    print('La cobertura PF de 200/1000 en la prueba gaussiana permanece deficiente')


if __name__=='__main__':main()
