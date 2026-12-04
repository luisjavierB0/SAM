"""Evaluacion emparejada: detector causal y baseline, desarrollo 501-505."""
import csv,json,time,sys
import numpy as np
from campana import ROOT,leer,estable
from estimadores import filtrar
from detector_puerta_fisica import detectar
from evaluar_optimizacion import nis_innov,comprobar

OUT=ROOT/'resultados'/'puerta_fisica';OUT.mkdir(exist_ok=True)

def det_metrics(trace,truth,events):
    d=trace[:,0].astype(int);t=np.arange(len(d))*10;v=np.array([int(z['puerta_real']) for z in truth]);delays=[]
    for a,b in events:
        hits=np.flatnonzero((t>=a)&(t<b)&(d==1));delays.append(None if not len(hits) else float(t[hits[0]]-a))
    starts=np.flatnonzero((d==1)&np.r_[True,d[:-1]==0])
    falsos=0
    for a in starts:
        b=a+1
        while b<len(d) and d[b]:b+=1
        if not v[a:b].any():falsos+=1
    return dict(eventos=len(events),omitidos=sum(x is None for x in delays),demoras_s=delays,fp_eventos=falsos,tp_muestras=int(np.sum((v==1)&(d==1))),fn_muestras=int(np.sum((v==1)&(d==0))),fp_muestras=int(np.sum((v==0)&(d==1))),tn_muestras=int(np.sum((v==0)&(d==0))))

def main(grupo="desarrollo"):
 rows=[];det=[]
 semillas=range(501,506) if grupo=="desarrollo" else range(601,606)
 for seed in semillas:
  for case in ('nominal','puerta_oculta','perdida','falla'):
   m=leer(ROOT/f'datos/{case}_{seed}_mediciones.csv');start=time.perf_counter_ns();candidate,trace=detectar(m);det_ns=time.perf_counter_ns()-start
   if case=='nominal': assert all(a['puerta_conocida']==b['puerta_conocida'] for a,b in zip(m,candidate))
   results={}
   for mode in ('original','detector'):
    if case=='nominal' and mode=='detector':
     for n in (200,1000):results[(mode,n)]=results[('original',n)]
     continue
    for n in (200,1000):
     reloj={'kf_ns':0,'pf_ns':0};diag=[];data=m if mode=='original' else candidate
     r=filtrar(data,n,900000+seed,tiempos=reloj,diagnosticos=diag);comprobar(r,n)
     results[(mode,n)]=(r,reloj,diag)
   # La verdad solo se usa despues de generar todos los resultados del detector y filtros.
   v=leer(ROOT/f'datos/{case}_{seed}_verdad.csv');tp=np.array([float(x['T_producto_C']) for x in v]);t=np.arange(len(tp))*10
   events=json.loads((ROOT/f'datos/{case}_{seed}_parametros_verdad.json').read_text(encoding='utf-8'))['eventos_puerta'];mask=estable(t,events)
   dm=det_metrics(trace,v,events);dm.update(seed=seed,escenario=case);det.append(dm)
   np.savez_compressed(OUT/f'detector_{case}_{seed}.npz',trace=trace)
   for mode in ('original','detector'):
    data=m if mode=='original' else candidate;r,clock,diag=results[(mode,200)]
    nis,imu,ilag=nis_innov(data,r,'original')
    for n in (200,1000):
     r,clock,diag=results[(mode,n)];sd=np.sqrt(r[:,8]);pvar=np.array([d['var_tp'] for d in diag]);anc=np.array([d['ancestros_despues'] for d in diag])
     mets=[('KF',r[:,3],r[:,3]-1.96*sd,r[:,3]+1.96*sd)] if n==200 else []
     mets.append((f'PF{n}',r[:,15],r[:,17],r[:,18]))
     for method,y,lo,hi in mets:
      for segment,sel in [('global',np.ones(len(t),bool)),('estable',mask)]:
       err=y[sel]-tp[sel];cost=(clock['kf_ns' if method=='KF' else 'pf_ns']+(det_ns if mode=='detector' and case!='nominal' else 0))/len(t)/1000
       rows.append(dict(seed=seed,escenario=case,modo=mode,metodo=method,segmento=segment,rmse=float(np.sqrt(np.mean(err**2))),sesgo=float(np.mean(err)),cobertura=float(np.mean((lo[sel]<=tp[sel])&(tp[sel]<=hi[sel]))),ancho=float(np.mean(hi[sel]-lo[sel])),ancho_max=float(np.max(hi[sel]-lo[sel])),varianza=float(np.mean(r[sel,8] if method=='KF' else pvar[sel])),neff=None if method=='KF' else float(np.mean(r[sel,19])),ancestros=None if method=='KF' else float(np.mean(anc[sel])),remuestreos=None if method=='KF' else int(r[sel,21].sum()),nis_global=nis if method=='KF' else None,innov_rtd_media=imu[0] if method=='KF' else None,innov_rtd_lag1=ilag[0] if method=='KF' else None,costo_us=cost))
   with (OUT/f'detalle_{grupo}.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
   (OUT/f'detector_{grupo}.json').write_text(json.dumps(det,indent=2),encoding='utf-8')
   print(seed,case,'completado',flush=True)
if __name__=='__main__':
    grupo=sys.argv[1] if len(sys.argv)>1 else 'desarrollo'
    if grupo not in ('desarrollo','independiente'):raise ValueError('Grupo invalido')
    main(grupo)
