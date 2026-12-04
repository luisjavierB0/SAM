"""Ajuste minimax empirico y bootstrap de trayectorias emparejadas."""
import csv,json
import numpy as np
from campana import ROOT
from intervalos_predictivos import ajuste
P=ROOT/'resultados/robusto';cases=('nominal','puerta_oculta','perdida','falla');methods=('KF','PF-200','PF-1000');seeds=list(range(620001,620041))
old=json.loads((ROOT/'resultados/balance_intervalos/parametros_calibrados.json').read_text(encoding='utf8'))
scores={m:{c:[] for c in cases} for m in methods}
for seed in seeds:
 for case in cases:
  with np.load(P/f'filtrado_calibracion_{seed}_{case}.npz') as f:
   y=f['tp'];mask=f['estable'];p=f['posterior']
   for j,m in enumerate(methods):scores[m][case].append(np.sort(np.maximum.reduce((p[j,1]-y,y-p[j,2],np.zeros(len(y))))[mask]))
rng=np.random.default_rng(620000);idx=rng.integers(0,40,(1000,40));weights=np.array([np.bincount(row,minlength=40)/40 for row in idx]);params={'semillas_calibracion':seeds,'semillas_prueba':list(range(630001,630041)),'bootstrap':1000,'objetivo':.95,'metodos':{}};diagnostics=[]
for m in methods:
 base=old['niveles'][m.replace('-','')]['95'];qs={c:ajuste(scores[m][c],.95) for c in cases};boot=[]
 for c in cases:
  arr=scores[m][c];lower=np.zeros(1000);upper=np.full(1000,max(x[-1] for x in arr))
  for _ in range(36):
   mid=(lower+upper)/2;cdf=np.vstack([np.searchsorted(x,mid,side='right')/len(x) for x in arr]).T;ok=np.sum(cdf*weights,axis=1)>=.95;upper=np.where(ok,mid,upper);lower=np.where(ok,lower,mid)
  boot.append(upper);diagnostics.append({'metodo':m,'escenario':c,'q95':qs[c],'bootstrap_q_2_5':float(np.quantile(upper,.025)),'bootstrap_q_97_5':float(np.quantile(upper,.975))})
 robust=max(base,*qs.values());maxboot=np.maximum(base,np.max(boot,axis=0));params['metodos'][m]={'anterior':base,'robusto':robust,'q95_por_escenario':qs,'escenario_critico':max(qs,key=qs.get),'bootstrap_q_robusto_ic95':[float(np.quantile(maxboot,.025)),float(np.quantile(maxboot,.975))]}
(P/'parametros_congelados.json').write_text(json.dumps(params,indent=2,ensure_ascii=False),encoding='utf8')
with (P/'cuantiles_calibracion.csv').open('w',encoding='utf8',newline='') as f:w=csv.DictWriter(f,fieldnames=diagnostics[0]);w.writeheader();w.writerows(diagnostics)
print(json.dumps(params['metodos'],indent=2))
