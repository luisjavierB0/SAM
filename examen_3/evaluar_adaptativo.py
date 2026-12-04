import csv,json,time,math
import numpy as np
from campana import ROOT,alarmas
from calibracion_adaptativa import amplitud
from intervalos_predictivos import ajuste
P=ROOT/'resultados/adaptativo';CASE=('nominal','puerta_oculta','perdida','falla');METHOD=('KF','PF-200','PF-1000');STRAT=('posterior','fijo','niveles','normalizado','seleccionada');SEG=('global','estable','perturbada')

def write(name,rows):
 with (P/name).open('w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
 cfg=json.loads((P/'parametros_adaptativos.json').read_text(encoding='utf8'));rows=[];alarms=[];front={}; rng=np.random.default_rng(97813)
 for seed in cfg['semillas_prueba']:
  for case in CASE:
   with np.load(P/f'filtrado_prueba_{seed}_{case}.npz') as f:d={k:f[k] for k in f.files}
   y=d['tp'];stable=d['estable'];features=d['indicadores']; n=len(y)
   for j,m in enumerate(METHOD):
    center,base_lo,base_hi=d['posterior'][j]
    for s in STRAT:
     actual=cfg['seleccion_por_metodo'][m] if s=='seleccionada' else s
     start=time.perf_counter_ns();q=amplitud(features,m,cfg,actual);lo=base_lo-q;hi=base_hi+q;cost=time.perf_counter_ns()-start
     valid=np.isfinite(center)&np.isfinite(lo)&np.isfinite(hi);assert valid.all() and np.all(lo<=hi)
     w=hi-lo;outside=(y< -50)|(y> -15);confirmed=(lo> -15)|(hi< -50);inside=(lo>=-50)&(hi<=-15);ind=~(confirmed|inside);covered=(lo<=y)&(y<=hi);err=center-y
     alarm=alarmas(y,lo,hi);alarms.append(dict(semilla=seed,escenario=case,metodo=m,estrategia=s,**alarm))
     for seg,mask in [('global',np.ones(n,bool)),('estable',stable),('perturbada',~stable)]:
      if not mask.any():continue
      extra_ns=int(d['tiempos'][3]) if actual in ('niveles','normalizado') else 0
      rows.append(dict(semilla=seed,escenario=case,metodo=m,estrategia=s,aplicada=actual,segmento=seg,n=int(mask.sum()),rmse=float(np.sqrt(np.mean(err[mask]**2))),sesgo=float(np.mean(err[mask])),cobertura=float(covered[mask].mean()),ancho_medio=float(w[mask].mean()),ancho_p95=float(np.quantile(w[mask],.95)),ancho_maximo=float(w[mask].max()),proporcion_le2=float((w[mask]<=2).mean()),dentro=int((inside&mask).sum()),fuera=int((confirmed&mask).sum()),indeterminada=int((ind&mask).sum()),falsas=int((confirmed&~outside&mask).sum()),omisiones=int((inside&outside&mask).sum()),fuera_real=int((outside&mask).sum()),tiempo_us_muestra=float((int(d['tiempos'][j])+extra_ns+cost)/n/1000),fallas_numericas=0))
     score=np.maximum.reduce((lo-y,y-hi,np.zeros(n)));front.setdefault((case,m,s),[]).append((score[stable],float(w[stable].mean()),float(w[stable].max())))
 write('metricas_por_trayectoria.csv',rows);(P/'alarmas_oficiales.json').write_text(json.dumps(alarms,indent=2,ensure_ascii=False),encoding='utf8')
 summaries=[]
 for case in CASE:
  for m in METHOD:
   for s in STRAT:
    for seg in SEG:
     a=[r for r in rows if r['escenario']==case and r['metodo']==m and r['estrategia']==s and r['segmento']==seg]
     if not a:continue
     cov=np.array([r['cobertura'] for r in a]);boot=cov[rng.integers(0,len(cov),size=(3000,len(cov)))].mean(axis=1)
     z=dict(escenario=case,metodo=m,estrategia=s,segmento=seg,trayectorias=len(a),cobertura_media=float(cov.mean()),cobertura_sd=float(cov.std(ddof=1)),cobertura_ic95_bajo=float(np.quantile(boot,.025)),cobertura_ic95_alto=float(np.quantile(boot,.975)),bootstrap_degenerado=bool(np.ptp(cov)<1e-12),hoeffding_radio_95=float(math.sqrt(math.log(40)/(2*len(cov)))))
     for k in ('rmse','sesgo','ancho_medio','ancho_p95','proporcion_le2','tiempo_us_muestra'):
      z[k+'_media']=float(np.mean([r[k] for r in a]));z[k+'_sd']=float(np.std([r[k] for r in a],ddof=1))
     z['ancho_maximo_observado']=max(r['ancho_maximo'] for r in a);z['falsas_muestras']=sum(r['falsas'] for r in a);z['omisiones_muestras']=sum(r['omisiones'] for r in a);z['fuera_real_muestras']=sum(r['fuera_real'] for r in a);z['indeterminadas_muestras']=sum(r['indeterminada'] for r in a);z['muestras']=sum(r['n'] for r in a);summaries.append(z)
 write('resumen_por_escenario.csv',summaries)
 frontier=[]
 for (case,m,s),groups in front.items():
  for target in (.90,.93,.95):
   extra=ajuste([g[0] for g in groups],target);frontier.append(dict(escenario=case,metodo=m,estrategia=s,objetivo=target,ampliacion_adicional_por_extremo=extra,ancho_medio_necesario=float(np.mean([g[1] for g in groups])+2*extra),ancho_maximo_observado=float(max(g[2] for g in groups)+2*extra),advertencia='Retrospectivo descriptivo; no se usa para seleccionar'))
 write('frontera_cobertura_ancho.csv',frontier)
 print('Filas por trayectoria:',len(rows),'resumen:',len(summaries),'frontera:',len(frontier))
if __name__=='__main__':main()
