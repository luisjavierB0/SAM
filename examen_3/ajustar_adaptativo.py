import json,csv
from pathlib import Path
import numpy as np
from campana import ROOT
from intervalos_predictivos import ajuste
from calibracion_adaptativa import amplitud
P=ROOT/'resultados'/'adaptativo'; CASES=('nominal','puerta_oculta','perdida','falla'); METHODS=('KF','PF-200','PF-1000')
D=json.loads((P/'indicador_desarrollo.json').read_text(encoding='utf8')); OLD=json.loads((ROOT/'resultados/balance_intervalos/parametros_calibrados.json').read_text(encoding='utf8'))

def load(seed,case,phase='calibracion'):
 with np.load(P/f'filtrado_{phase}_{seed}_{case}.npz') as f:return {k:f[k] for k in f.files}

def fit(seeds):
 cfg={'indice_indicador':D['elegido']['indice'],'umbral_desarrollo':D['elegido']['umbral'],'metodos':{}}
 for j,m in enumerate(METHODS):
  low=[];high=[];normalized=[];lo_seeds=set();hi_seeds=set()
  for seed in seeds:
   for case in CASES:
    d=load(seed,case);mask=d['estable'];p=d['posterior'][j];y=d['tp'];score=np.maximum.reduce((p[1]-y,y-p[2],np.zeros(len(y))));risk=d['indicadores'][:,cfg['indice_indicador']];a=mask&(risk<cfg['umbral_desarrollo']);b=mask&~a
    if a.any():low.append(score[a]);lo_seeds.add(seed)
    if b.any():high.append(score[b]);hi_seeds.add(seed)
    normalized.append(score[mask]/(.5+risk[mask]/cfg['umbral_desarrollo']))
  if min(len(lo_seeds),len(hi_seeds))<10:raise ValueError('Soporte insuficiente para niveles')
  ql=ajuste(low,.95);qh=ajuste(high,.95)
  cfg['metodos'][m]={'fijo':OLD['niveles'][m.replace('-','')]['95'],'niveles':{'bajo':ql,'alto':max(ql,qh),'alto_sin_restriccion':qh,'grupos_bajo':len(low),'grupos_alto':len(high),'semillas_bajo':len(lo_seeds),'semillas_alto':len(hi_seeds)},'normalizado':ajuste(normalized,.95)}
 return cfg

def rows(cfg,seeds):
 out=[]
 for seed in seeds:
  for case in CASES:
   d=load(seed,case);y=d['tp'];mask=d['estable'];feat=d['indicadores']
   for j,m in enumerate(METHODS):
    p=d['posterior'][j]
    for s in ('fijo','niveles','normalizado'):
     q=amplitud(feat,m,cfg,s);lo=p[1]-q;hi=p[2]+q;w=hi-lo;outside=(y< -50)|(y> -15);confirmed=(lo> -15)|(hi< -50);inside=(lo>=-50)&(hi<=-15);ind=~(confirmed|inside)
     out.append(dict(semilla=seed,escenario=case,metodo=m,estrategia=s,cobertura=float(((lo<=y)&(y<=hi))[mask].mean()),ancho=float(w[mask].mean()),maximo=float(w[mask].max()),falsas=float((confirmed&~outside)[mask].mean()),indeterminada=float(ind[mask].mean())))
 return out

def main():
 train=fit(range(560001,560021));rr=rows(train,range(560021,560031));p=P/'seleccion_calibracion.csv'
 with p.open('w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
 decision={}
 for m in METHODS:
  by={}
  for s in ('fijo','niveles','normalizado'):
   groups={c:[r for r in rr if r['metodo']==m and r['estrategia']==s and r['escenario']==c] for c in CASES}
   by[s]={'coberturas':{c:float(np.mean([r['cobertura'] for r in a])) for c,a in groups.items()},'ancho_medio':float(np.mean([r['ancho'] for a in groups.values() for r in a])),'maximo':max(r['maximo'] for a in groups.values() for r in a),'falsas':float(np.mean([r['falsas'] for a in groups.values() for r in a])),'indeterminada':float(np.mean([r['indeterminada'] for a in groups.values() for r in a]))}
  base=by['fijo'];eligible=[]
  for s in ('niveles','normalizado'):
   a=by[s];checks={'asociacion':bool(D['evidencia_positiva']),'peor_escenario_mejora_2pp':max(abs(v-.95) for v in base['coberturas'].values())-max(abs(v-.95) for v in a['coberturas'].values())>=.02,'sin_caida_3pp':all(a['coberturas'][c]>=base['coberturas'][c]-.03 for c in CASES),'ancho_maximo':a['maximo']<=2.,'sin_mas_falsas':a['falsas']<=base['falsas']+1e-12,'indeterminacion':a['indeterminada']<=base['indeterminada']+.02}
   a['criterios']=checks
   if all(checks.values()):eligible.append(s)
  selected=min(eligible,key=lambda s:by[s]['ancho_medio']) if eligible else 'fijo';decision[m]={'seleccionada':selected,'resumen':by}
 final=fit(range(560001,560031));final.update({'seleccion_por_metodo':{m:decision[m]['seleccionada'] for m in METHODS},'semillas_desarrollo':list(range(550001,550021)),'semillas_calibracion':list(range(560001,560031)),'semillas_prueba':list(range(570001,570031)),'aclaracion':'Calibracion empirica, sin garantia conformal ante dependencia temporal. Los intervalos no se recortan.'})
 for name,obj in [('parametros_ajuste_20.json',train),('decision_devcal.json',decision),('parametros_adaptativos.json',final)]: (P/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf8')
 print(json.dumps(decision,indent=2,ensure_ascii=False))
if __name__=='__main__':main()

