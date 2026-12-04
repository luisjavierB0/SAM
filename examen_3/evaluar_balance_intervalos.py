"""Evaluacion externa; bootstrap por trayectoria y sin recortar anchos."""
import csv,json,time
from collections import defaultdict
from pathlib import Path
import numpy as np
from campana import alarmas
from intervalos_predictivos import ampliar,ajuste
from diagnosticar_balance_intervalos import ancho_normal
P=Path(__file__).resolve().parent/'resultados'/'balance_intervalos'
CASES=('nominal','puerta_oculta','perdida','falla');METHODS=('KF','PF200','PF1000')

def write(path,rows):
 fields=list(dict.fromkeys(k for row in rows for k in row))
 with path.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def main():
 params=json.loads((P/'parametros_calibrados.json').read_text(encoding='utf-8'));seeds=range(470001,470021);rows=[];front=[];alarms=[];error_groups=defaultdict(list)
 for seed in seeds:
  for case in CASES:
   with np.load(P/f'filtrado_prueba_{seed}_{case}.npz') as d:
    y=d['tp'];stable=d['estable'].astype(bool)
    for j,meth in enumerate(METHODS):
     for condition in ('baseline','fisico','predictivo85','predictivo90','predictivo95'):
      source='fisico' if condition=='fisico' else 'baseline';center,lo,hi=d[source][j];clock=d['tiempo_'+source];extra=0
      if condition.startswith('predictivo'):
       level=condition[-2:];q=params['niveles'][meth][level];t0=time.perf_counter_ns();lo,hi=ampliar(lo,hi,q);extra=time.perf_counter_ns()-t0
      if np.any(lo>hi):raise ValueError('Intervalo invertido')
      width=hi-lo;err=center-y;clockj=int(clock[j])+int(clock[3]);us=(clockj+extra)/len(y)/1000
      for segment,mask in [('global',np.ones(len(y),bool)),('estable',stable),('perturbada',~stable)]:
       if not mask.any():continue
       error=err[mask];w=width[mask];inside=(lo[mask]<=y[mask])&(y[mask]<=hi[mask]);outside_true=(y[mask]<-50)|(y[mask]>-15)
       out_interval=(lo[mask]>-15)|(hi[mask]<-50);in_interval=(lo[mask]>=-50)&(hi[mask]<=-15);indeterminate=~(out_interval|in_interval)
       denom=int(np.sum(~outside_true));miss_denom=int(np.sum(outside_true))
       rows.append(dict(semilla=seed,escenario=case,metodo=meth,condicion=condition,segmento=segment,muestras=int(mask.sum()),rmse=float(np.sqrt(np.mean(error**2))),sesgo=float(error.mean()),cobertura=float(inside.mean()),ancho_medio=float(w.mean()),ancho_p95=float(np.quantile(w,.95)),ancho_max=float(w.max()),proporcion_ancho_le2=float((w<=2).mean()),falsas_muestras=int(np.sum(out_interval&~outside_true)),tasa_falsas=float(np.sum(out_interval&~outside_true)/denom) if denom else '',omisiones_muestras=int(np.sum(in_interval&outside_true)),tasa_omisiones=float(np.sum(in_interval&outside_true)/miss_denom) if miss_denom else '',indeterminadas=float(indeterminate.mean()),fuera_real=miss_denom,costo_us=float(us),fallas=0))
      am=alarmas(y,lo,hi);am.update(semilla=seed,escenario=case,metodo=meth,condicion=condition);alarms.append(am)
      if condition in ('baseline','fisico'):
       error_groups[(case,meth,condition)].append(err[stable])
       for w in np.arange(.2,2.01,.1):
        covered=np.abs(err[stable])<=w/2
        front.append(dict(semilla=seed,escenario=case,metodo=meth,condicion=condition,ancho=float(round(w,1)),cobertura=float(covered.mean())))
  print('Prueba procesada',seed,flush=True)
 write(P/'prueba_detalle.csv',rows);write(P/'frontera_detalle.csv',front)
 (P/'alarmas_prueba.json').write_text(json.dumps(alarms,indent=2,ensure_ascii=False),encoding='utf-8')
 groups=defaultdict(list)
 for x in rows:groups[(x['escenario'],x['metodo'],x['condicion'],x['segmento'])].append(x)
 rng=np.random.default_rng(990712);summary=[]
 cols=('rmse','sesgo','cobertura','ancho_medio','ancho_p95','ancho_max','proporcion_ancho_le2','tasa_falsas','tasa_omisiones','indeterminadas','costo_us')
 for key,vals in groups.items():
  assert len(vals)==20
  row=dict(zip(('escenario','metodo','condicion','segmento'),key));row['trayectorias']=20;row['fallas']=sum(v['fallas'] for v in vals)
  for col in cols:
   z=np.array([float(v[col]) for v in vals if v[col]!='']);
   if not len(z):continue
   row[col+'_media']=float(z.mean());row[col+'_sd']=float(z.std(ddof=1)) if len(z)>1 else 0.;row[col+'_min']=float(z.min());row[col+'_max']=float(z.max())
   if col=='cobertura' and len(z)>1:
    draws=rng.integers(0,len(z),size=(2000,len(z)));ci=np.quantile(z[draws].mean(axis=1),[.025,.975]);row['cobertura_ic95_inferior']=float(ci[0]);row['cobertura_ic95_superior']=float(ci[1])
  summary.append(row)
 write(P/'prueba_resumen.csv',summary)
 # Ancho fijo minimo descriptivo, calculado en prueba despues de congelar.
 widths=[]
 for (case,meth,mode),groups_ in error_groups.items():
  assert len(groups_)==20;mu=float(np.mean([x.mean() for x in groups_]));variance=float(np.mean([np.mean(x*x) for x in groups_])-mu*mu);sd=np.sqrt(max(0,variance));row=dict(escenario=case,metodo=meth,modo=mode,trayectorias=20,sesgo=mu,dispersion=float(sd))
  for p in (.85,.9,.95):
   tag=str(round(p*100));row['ancho_empirico_'+tag]=2*ajuste([np.abs(x) for x in groups_],p);row['ancho_gauss_'+tag]=ancho_normal(mu,sd,p)
  widths.append(row)
 write(P/'ancho_requerido_prueba.csv',widths)
 fgroups=defaultdict(list)
 for x in front:fgroups[(x['escenario'],x['metodo'],x['condicion'],x['ancho'])].append(x)
 fsummary=[]
 for key,vals in fgroups.items():
  z=np.array([v['cobertura'] for v in vals]);assert len(z)==20;draws=rng.integers(0,20,size=(2000,20));ci=np.quantile(z[draws].mean(axis=1),[.025,.975]);fsummary.append(dict(zip(('escenario','metodo','condicion','ancho'),key))|dict(trayectorias=20,cobertura_media=float(z.mean()),cobertura_sd=float(z.std(ddof=1)),ic95_inferior=float(ci[0]),ic95_superior=float(ci[1])))
 write(P/'frontera_resumen.csv',fsummary)
 print('Resumen independiente:',len(rows),'filas;',len(summary),'grupos;',len(widths),'anchos y',len(fsummary),'puntos')
if __name__=='__main__':main()
