"""Verifica ancho máximo estable del candidato en desarrollo, sin ajustar nada."""
import csv,json
import numpy as np
from campana import ROOT,leer,estable
from detector_puerta_fisica import detectar
from estimadores import filtrar
out=[]
for seed in range(501,506):
 for case in ('nominal','puerta_oculta','perdida','falla'):
  m=leer(ROOT/f'datos/{case}_{seed}_mediciones.csv');d,_=detectar(m)
  events=json.loads((ROOT/f'datos/{case}_{seed}_parametros_verdad.json').read_text(encoding='utf-8'))['eventos_puerta'];mask=estable(np.arange(len(m))*10,events)
  for n in (200,1000):
   r=filtrar(d,n,900000+seed)
   if n==200:out.append(dict(seed=seed,escenario=case,metodo='KF',maximo=float(np.max(3.92*np.sqrt(r[mask,8])))))
   out.append(dict(seed=seed,escenario=case,metodo=f'PF{n}',maximo=float(np.max(r[mask,18]-r[mask,17]))))
  with (ROOT/'resultados/puerta_fisica/anchos_maximos_desarrollo.csv').open('w',newline='',encoding='utf-8') as f:
   w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
  print(seed,case,flush=True)
assert max(x['maximo'] for x in out)<=2
