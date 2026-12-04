"""KF/PF sin cambios: fuentes oficiales y controles emparejados."""
import csv,hashlib,json,sys,time,os,random
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from estimadores import P0,Q,R,filtrar
from campana import ROOT,leer
from comparacion_ab import adaptar,mascara_estable
from evaluar_optimizacion import nis_innov,comprobar
from consistencia import crear

OUT=ROOT/'resultados'/'comparacion_controlada'
SEEDS=[int(os.environ['COMPARACION_SEMILLA'])] if os.environ.get('COMPARACION_SEMILLA') else list(range(1701,1706))
DEST=OUT / ('parte_'+str(SEEDS[0])) if len(SEEDS)==1 else OUT
DEST.mkdir(parents=True,exist_ok=True)
CASES=('nominal','puerta_oculta','perdida','falla')
COND=('A_referencia','B_fijo_puerta','B_fijo_modo_oficial','C_sesgos','E_parametros','D_completo')
FIELDS=('t_s','q_frio_W','T_amb_C','T_RTD_C','T_NTC_C','T_pared_C','puerta_conocida')

def paired(d,idx,case,cond,seed):
 physical=2 if case=='falla' else 0
 x=d['estados'][physical,idx];q=d['potencias'][physical,idx];door=d['puertas_muestra'][idx]
 te=float(d['ambiente'][idx]);rng=np.random.default_rng(seed+8000000)
 ruido=rng.standard_normal((4321,3))*np.sqrt(np.diag(R))
 bias=np.random.default_rng(seed+9000000).uniform(-.3,.3,3)
 if cond=='D_completo':
  e=d['errores'][physical,:,idx,:].T
  z=np.column_stack((x[:,0]+e[:,0],x[:,0]+e[:,1],x[:,2]+d['pared_error'][physical,idx]))
 else:
  z=x[:,[0,0,2]]+ruido+(bias if cond in ('C_sesgos','E_parametros') else 0.)
 known=(cond=='B_fijo_puerta' or case=='nominal')
 rows=[];truth=[]
 for k in range(4321):
  missing=case=='perdida' and 2160<=k<2220
  vals=['']*3 if missing else [str(float(v)) for v in z[k]]
  rows.append(dict(zip(FIELDS,[str(k*10),str(float(q[k])),str(te),*vals,str(int(door[k])) if known else ''])))
  truth.append({'t_s':str(k*10),'T_producto_C':str(float(x[k,1])),'puerta_real':str(int(door[k]))})
 return rows,truth

def metric(r,diag,tp,mask,method,clock,nis,imu,lag):
 if method=='KF':
  mean=r[:,3];sd=np.sqrt(r[:,8]);lo=mean-1.96*sd;hi=mean+1.96*sd;var=r[:,8]
 else:
  mean=r[:,15];lo=r[:,17];hi=r[:,18];var=np.array([x['var_tp'] for x in diag])
 er=mean[mask]-tp[mask]
 return dict(rmse=float(np.sqrt(np.mean(er**2))),sesgo=float(np.mean(er)),cobertura=float(np.mean((lo[mask]<=tp[mask])&(tp[mask]<=hi[mask]))),ancho=float(np.mean(hi[mask]-lo[mask])),varianza=float(np.mean(var[mask])),nis_global=nis if method=='KF' else '',innov_rtd_media_global=imu[0] if method=='KF' else '',innov_rtd_lag1_global=lag[0] if method=='KF' else '',neff_medio='' if method=='KF' else float(r[mask,19].mean()),frecuencia_remuestreo='' if method=='KF' else float(r[mask,21].mean()),tiempo_us_muestra=float(clock['kf_ns' if method=='KF' else 'pf_ns']/len(r)/1000))

def main():
 sourcehash=hashlib.sha256((ROOT/'estimadores.py').read_bytes()).hexdigest();p0=P0.copy();q0=Q.copy();r0=R.copy()
 with np.load(OUT/'gemelo_fijo.npz') as f:fixed={k:f[k] for k in f.files}
 with np.load(OUT/'gemelo_variable.npz') as f:var={k:f[k] for k in f.files}
 assert np.array_equal(fixed['puertas_muestra'],var['puertas_muestra']) and np.array_equal(fixed['ambiente'],var['ambiente'])
 filas=[];controles=[]
 for seed in SEEDS:
  i=seed-1701
  rng_verificacion=random.Random(seed)
  nominal=np.array([6000,60000,30000,8,3,.8,.15,12.])
  esperado=nominal*np.array([rng_verificacion.uniform(.9,1.1) for _ in nominal])
  assert np.array_equal(var['parametros'][i],esperado)
  for case in CASES:
   shared={}
   for cond in COND:
    if cond=='A_referencia':
     m=adaptar(leer(OUT/f'referencia/{case}_{seed}_mediciones.csv'),case)
     truth=leer(OUT/f'referencia/{case}_{seed}_verdad.csv')
    else:m,truth=paired(var if cond in ('E_parametros','D_completo') else fixed,i,case,cond,seed)
    assert len(m)==len(truth)==4321 and all(float(z['t_s'])==10*k for k,z in enumerate(m))
    assert not any(key in m[0] for key in ('T_producto_C','puerta_real'))
    if case=='perdida':assert sum(x['T_RTD_C']=='' for x in m)==60
    if case=='falla':assert all(float(x['q_frio_W'])==0 for x in m[1440:2160])
    cachekey='fijo_nominal' if case=='nominal' and cond in ('B_fijo_puerta','B_fijo_modo_oficial') else cond
    if cachekey in shared: results=shared[cachekey]
    else:
     results={}
     for n in (200,1000):
      clock={'kf_ns':0,'pf_ns':0};diag=[]
      result=filtrar(m,n=n,semilla=900000+seed,tiempos=clock,diagnosticos=diag)
      comprobar(result,n);results[n]=(result,diag,clock)
     assert np.array_equal(results[200][0][:,:14],results[1000][0][:,:14],equal_nan=True)
     shared[cachekey]=results
    tp=np.array([float(x['T_producto_C']) for x in truth]);stable=mascara_estable(truth)
    rr=results[200][0];nis,imu,lag=nis_innov(m,rr,'original')
    for method,n in [('KF',200),('PF200',200),('PF1000',1000)]:
     r,diag,clock=results[n]
     for segment,mask in [('global',np.ones(len(tp),bool)),('estable',stable)]:
      filas.append(dict(semilla=seed,escenario=case,condicion=cond,metodo=method,segmento=segment,**metric(r,diag,tp,mask,method,clock,nis,imu,lag)))
    print(seed,case,cond,flush=True)
   with (DEST/'detalle.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=filas[0]);w.writeheader();w.writerows(filas)
  # Modelo gaussiano exactamente compatible: prueba adicional, no gemelo E2.
  m,v=crear(seed,4321);tp=v[:,1]
  for n in (200,1000):
   clock={'kf_ns':0,'pf_ns':0};diag=[];r=filtrar(m,n=n,semilla=900000+seed,tiempos=clock,diagnosticos=diag);comprobar(r,n)
   nis,imu,lag=nis_innov(m,r,'original') if n==200 else (0,[0],[0])
   for method in (['KF',f'PF{n}'] if n==200 else [f'PF{n}']):
    controles.append(dict(semilla=seed,metodo=method,**metric(r,diag,tp,np.ones(len(tp),bool),method,clock,nis,imu,lag)))
  with (DEST/'control_gaussiano.csv').open('w',newline='',encoding='utf-8') as f:
   w=csv.DictWriter(f,fieldnames=controles[0]);w.writeheader();w.writerows(controles)
 assert np.array_equal(p0,P0) and np.array_equal(q0,Q) and np.array_equal(r0,R)
 assert sourcehash==hashlib.sha256((ROOT/'estimadores.py').read_bytes()).hexdigest()
 groups=defaultdict(list)
 for r in filas:groups[(r['escenario'],r['condicion'],r['metodo'],r['segmento'])].append(r)
 summary=[]
 for key,vals in groups.items():
  assert len(vals)==len(SEEDS)
  row=dict(zip(('escenario','condicion','metodo','segmento'),key));row['trayectorias']=len(vals)
  for col in ('rmse','sesgo','cobertura','ancho','varianza','nis_global','innov_rtd_media_global','innov_rtd_lag1_global','neff_medio','frecuencia_remuestreo','tiempo_us_muestra'):
   x=np.array([float(v[col]) for v in vals if v[col]!=''])
   if len(x):row[col+'_media']=float(x.mean());row[col+'_sd']=float(x.std(ddof=1) if len(x)>1 else 0.);row[col+'_min']=float(x.min());row[col+'_max']=float(x.max())
  summary.append(row)
 fields=list(dict.fromkeys(k for row in summary for k in row))
 with (DEST/'tabla_comparativa.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(summary)
 (DEST/'configuracion.json').write_text(json.dumps(dict(semillas=list(SEEDS),P0=P0.tolist(),Q=Q.tolist(),R=R.tolist(),hash_estimadores=sourcehash,condiciones=list(COND),referencia_puerta='nominal conocida, demas oculta',control='C vs B_mismo_modo sesgos; E vs C parametros termicos',advertencia='B sin ruido de proceso Q; G es el control gaussiano exacto; simuladores no comparten sorteos'),indent=2),encoding='utf-8')
 fig,axes=plt.subplots(1,2,figsize=(12,4.5),sharey=True,constrained_layout=True)
 labels=['Referencia','Fijo conocida','Fijo modo oficial','Sesgos','Parametros','Completo'];xx=np.arange(6);bar=.24
 for ax,case in zip(axes,('nominal','puerta_oculta')):
  for j,meth in enumerate(('KF','PF200','PF1000')):
   vals=[next(z for z in summary if z['escenario']==case and z['metodo']==meth and z['condicion']==c and z['segmento']=='global') for c in COND]
   ax.bar(xx+(j-1)*bar,[100*z['cobertura_media'] for z in vals],bar,label=meth)
   ax.errorbar(xx+(j-1)*bar,[100*z['cobertura_media'] for z in vals],yerr=[100*z['cobertura_sd'] for z in vals],fmt='none',ecolor='black',capsize=2,lw=.7)
  ax.axhline(95,color='black',ls='--',lw=.8);ax.set_title(case.replace('_',' '));ax.set_xticks(xx,labels,rotation=35,ha='right');ax.set_ylim(0,155);ax.grid(axis='y',alpha=.2)
 axes[0].set_ylabel('Cobertura media (%) ± DE entre trayectorias');axes[1].legend();fig.savefig(DEST/'cobertura_comparada.png',dpi=160);plt.close(fig)
 print('Comparacion completa',len(filas),'filas; estimadores intactos',flush=True)
if __name__=='__main__':main()
