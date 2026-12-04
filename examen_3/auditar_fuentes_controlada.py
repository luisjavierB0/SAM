import csv,json
from pathlib import Path
import numpy as np
P=Path('examen_3/resultados/comparacion_controlada')
with np.load(P/'gemelo_variable.npz') as f:d={k:f[k] for k in f.files}
rows=[]
for i,seed in enumerate(range(1701,1706)):
 with (P/f'referencia/nominal_{seed}_mediciones.csv').open(newline='') as f:m=list(csv.DictReader(f))
 with (P/f'referencia/nominal_{seed}_verdad.csv').open(newline='') as f:v=list(csv.DictReader(f))
 ref=np.array([[float(a['T_RTD_C'])-float(b['T_aire_C']),float(a['T_NTC_C'])-float(b['T_aire_C']),float(a['T_pared_C'])-float(b['T_pared_C'])] for a,b in zip(m,v)])
 own=np.column_stack((d['errores'][0,0,i],d['errores'][0,1,i],d['pared_error'][0,i]))
 for name,e in [('referencia',ref),('propio',own)]:
  rows.append(dict(semilla=seed,fuente=name,media_rtd=float(e[:,0].mean()),media_ntc=float(e[:,1].mean()),media_pared=float(e[:,2].mean()),std_rtd=float(e[:,0].std()),std_ntc=float(e[:,1].std()),std_pared=float(e[:,2].std())))
with (P/'residuos_instrumentacion.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print('Residuos de instrumentacion por trayectoria:',len(rows))
