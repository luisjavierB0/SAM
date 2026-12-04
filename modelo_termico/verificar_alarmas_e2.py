"""Verifica la lógica de alarmas aplicada a intervalos de medición del aire."""
import csv,json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent/'resultados'
def clasificar(lo,hi):
 lo=np.asarray(lo);hi=np.asarray(hi);assert np.all(lo<=hi)
 dentro=(lo>=-50)&(hi<=-15);fuera=(lo>-15)|(hi<-50);return dentro,fuera,~(dentro|fuera)
# Extremos incluidos, ambos lados, intersecciones y omisión, sin usar verdad para clasificar.
d,f,i=clasificar(np.array([-50.,-14.,-52.,-16.,-51.]),np.array([-15.,-13.,-51.,-14.,-49.]))
assert d.tolist()==[True,False,False,False,False] and f.tolist()==[False,True,True,False,False] and i.tolist()==[False,False,False,True,True]
limits=json.loads((P/'campana/limites_fijados_desarrollo.json').read_text(encoding='utf8'))['limites_error_C']['nominal'];out=[]
for scenario in ('cerrada','manual','aleatoria'):
 with (P/f'mediciones_calibradas_{scenario}.csv').open(encoding='utf8',newline='') as f:rows=list(csv.DictReader(f))
 truth=np.array([float(r['aire_verdadero_C']) for r in rows]);real=(truth<-50)|(truth>-15)
 for j,channel in enumerate(('RTD','NTC')):
  meas=np.array([float(r['rtd_calibrada_C' if j==0 else 'ntc_calibrada_C']) for r in rows]);assert np.isfinite(meas).all()
  low=meas-limits[j][1];high=meas-limits[j][0];inside,outside,ind=clasificar(low,high)
  out.append({'escenario':scenario,'canal':channel,'muestras':len(rows),'aire_real_fuera':int(real.sum()),'dentro':int(inside.sum()),'fuera_confirmado':int(outside.sum()),'indeterminado':int(ind.sum()),'falsas_confirmaciones':int((outside&~real).sum()),'omisiones':int((inside&real).sum()),'tasa_omisiones':None if not real.any() else float((inside&real).sum()/real.sum()),'demora_s':None})
(P/'alarmas_aire_complementarias.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf8')
print('Alarmas sintéticas y tres trayectorias de aire:',len(out),'canales evaluados; no son alarmas de Tp')
