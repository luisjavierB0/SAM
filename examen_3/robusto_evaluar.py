"""Evaluacion por trayectoria; bootstrap emparejado, sin modificar q."""
import csv,json,time
import numpy as np
from campana import ROOT,alarmas
P=ROOT/'resultados/robusto';cases=('nominal','puerta_oculta','perdida','falla');methods=('KF','PF-200','PF-1000');par=json.loads((P/'parametros_congelados.json').read_text(encoding='utf8'))
def write(name,rows):
 with (P/name).open('w',encoding='utf8',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
rows=[];alarms=[]
for seed in par['semillas_prueba']:
 for case in cases:
  with np.load(P/f'filtrado_prueba_{seed}_{case}.npz') as f:d={k:f[k] for k in f.files}
  y=d['tp'];stable=d['estable'];n=len(y)
  for j,m in enumerate(methods):
   center,low,high=d['posterior'][j];err=center-y
   for mode,q in [('posterior',0.),('fijo',par['metodos'][m]['anterior']),('robusto',par['metodos'][m]['robusto'])]:
    lo=low-q;hi=high+q;assert np.isfinite(lo).all() and np.isfinite(hi).all() and np.all(lo<=hi);w=hi-lo;covered=(lo<=y)&(y<=hi);outside=(y<-50)|(y>-15);inc=(lo>=-50)&(hi<=-15);out=(lo>-15)|(hi<-50);ind=~(inc|out)
    alarms.append(dict(semilla=seed,escenario=case,metodo=m,estrategia=mode,**alarmas(y,lo,hi)))
    for segment,mask in [('global',np.ones(n,bool)),('estable',stable),('perturbada',~stable)]:
     if not mask.any():continue
     rows.append(dict(semilla=seed,escenario=case,metodo=m,estrategia=mode,segmento=segment,n=int(mask.sum()),rmse=float(np.sqrt(np.mean(err[mask]**2))),sesgo=float(err[mask].mean()),cobertura=float(covered[mask].mean()),ancho_medio=float(w[mask].mean()),ancho_p95=float(np.quantile(w[mask],.95)),ancho_maximo=float(w[mask].max()),fraccion_le2=float((w[mask]<=2).mean()),dentro=int((inc&mask).sum()),fuera=int((out&mask).sum()),indeterminado=int((ind&mask).sum()),falsas=int((out&~outside&mask).sum()),omisiones=int((inc&outside&mask).sum()),fuera_real=int((outside&mask).sum()),tiempo_us_muestra=float(d['tiempos'][j]/n/1000),fallas_numericas=0))
write('metricas_por_trayectoria.csv',rows);(P/'alarmas_oficiales.json').write_text(json.dumps(alarms,indent=2,ensure_ascii=False),encoding='utf8')
rng=np.random.default_rng(630000);bootstrap=rng.integers(0,40,(5000,40));summary=[];comparisons=[]
for case in cases:
 for m in methods:
  for segment in ('global','estable','perturbada'):
   sub={mode:sorted((x for x in rows if x['escenario']==case and x['metodo']==m and x['segmento']==segment and x['estrategia']==mode),key=lambda x:x['semilla']) for mode in ('posterior','fijo','robusto')}
   assert all(len(v)==40 for v in sub.values())
   for mode,a in sub.items():
    cv=np.array([x['cobertura'] for x in a]);bs=cv[bootstrap].mean(axis=1);z={'escenario':case,'metodo':m,'segmento':segment,'estrategia':mode,'trayectorias':len(a),'cobertura_media':float(cv.mean()),'cobertura_sd':float(cv.std(ddof=1)),'cobertura_ic95_inferior':float(np.quantile(bs,.025)),'cobertura_ic95_superior':float(np.quantile(bs,.975)),'trayectorias_cobertura_ge95':float((cv>=.95).mean()),'bootstrap_degenerado':bool(np.ptp(cv)<1e-12)}
    for k in ('rmse','sesgo','ancho_medio','ancho_p95','fraccion_le2','tiempo_us_muestra'):z[k+'_media']=float(np.mean([x[k] for x in a]));z[k+'_sd']=float(np.std([x[k] for x in a],ddof=1))
    z.update(ancho_maximo=max(x['ancho_maximo'] for x in a),falsas=sum(x['falsas'] for x in a),omisiones=sum(x['omisiones'] for x in a),indeterminadas=sum(x['indeterminado'] for x in a),muestras_fuera_real=sum(x['fuera_real'] for x in a));summary.append(z)
   diff=np.array([a['cobertura']-b['cobertura'] for a,b in zip(sub['robusto'],sub['fijo'])]);bs=diff[bootstrap].mean(axis=1);comparisons.append(dict(escenario=case,metodo=m,segmento=segment,diferencia_media=float(diff.mean()),ic95_inferior=float(np.quantile(bs,.025)),ic95_superior=float(np.quantile(bs,.975)),trayectorias_con_mejora=int((diff>1e-12).sum()),trayectorias_sin_cambio=int((abs(diff)<=1e-12).sum())))
write('resumen_por_escenario.csv',summary);write('diferencias_pareadas.csv',comparisons);print('Evaluadas',len(rows),'metricas y',len(summary),'resumenes')
