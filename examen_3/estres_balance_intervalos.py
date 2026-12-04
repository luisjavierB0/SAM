"""Estres historico no oficial: efecto de q fijo en alarmas."""
import csv,json
from pathlib import Path
import numpy as np
from campana import alarmas
from estimadores import filtrar
from puerta_probabilistica_experimental import clasificar,filtrar_mixto
from intervalos_predictivos import ampliar
P=Path(__file__).resolve().parent/'resultados'/'balance_intervalos';S=P.parent/'cierre'/'estres'
with (S/'mediciones.csv').open(newline='',encoding='utf-8') as f:m=list(csv.DictReader(f))
with np.load(S/'estimaciones.npz') as z:r=z['pf200'].copy();r2=z['pf1000'].copy()
assert np.array_equal(r[:80],filtrar(m[:80],200,900909),equal_nan=True)
pm,_=clasificar(m);f=filtrar_mixto();p=f(pm,200,900909);p2=f(pm,1000,900909)
with (S/'verdad.csv').open(newline='',encoding='utf-8') as z:v=list(csv.DictReader(z))
y=np.array([float(x['Tp_C']) for x in v]);q=json.loads((P/'parametros_calibrados.json').read_text(encoding='utf-8'))['niveles'];out=[]
for source,a,b in [('baseline',r,r2),('fisico',p,p2)]:
 sigma=np.sqrt(a[:,8]);bounds={'KF':(a[:,3]-1.96*sigma,a[:,3]+1.96*sigma),'PF200':(a[:,17],a[:,18]),'PF1000':(b[:,17],b[:,18])}
 for met,(lo,hi) in bounds.items():
  for level in (['original','85','90','95'] if source=='baseline' else ['original']):
   l,h=(lo,hi) if level=='original' else ampliar(lo,hi,q[met][level])
   out.append({'fuente':source,'metodo':met,'nivel':level,**alarmas(y,l,h)})
(P/'estres_909_alarmas.json').write_text(json.dumps({'tipo':'ESTRES PREEXISTENTE, NO OFICIAL, 12 h de falla; nunca utilizado para ajuste o prueba','semilla':909,'max_Tp_C':float(y.max()),'resultados':out},indent=2,ensure_ascii=False),encoding='utf-8')
print('Estres no oficial procesado:',len(out),'comparaciones')
