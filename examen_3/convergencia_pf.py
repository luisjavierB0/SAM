"""Convergencia PF y candidato sistematico ordenado por Tp, sin cambiar el baseline."""
import csv,inspect,os,time
from pathlib import Path
import numpy as np
import estimadores as e
from consistencia import crear

OUT=Path(__file__).resolve().parent/'resultados'/'convergencia_pf'
OUT.mkdir(parents=True,exist_ok=True)
src=inspect.getsource(e.filtrar);old='indices=remuestrear(pesos,rng)'
assert src.count(old)==1
src=src.replace('def filtrar(', 'def filtrar_ordenado(').replace(old,'orden=np.argsort(particulas[:,1]);indices=orden[remuestrear(pesos[orden],rng)]')
namespace=e.__dict__.copy();exec(src,namespace);ordenado=namespace['filtrar_ordenado']

def evaluar(data,truth,n,pfseed,mode):
 diag=[];clock={'kf_ns':0,'pf_ns':0};f=e.filtrar if mode=='original' else ordenado
 start=time.perf_counter();r=f(data,n,pfseed,tiempos=clock,diagnosticos=diag);elapsed=time.perf_counter()-start
 assert np.all(np.isfinite(r[:,[3,8,15,17,18,19,20,21]])) and np.max(np.abs(r[:,20]-1))<1e-10
 assert np.all((r[:,19]>=1-1e-8)&(r[:,19]<=n+1e-6))
 tp=truth[:,1];pf=r[:,15];kf=r[:,3];v=np.array([x['var_tp'] for x in diag]);anc=np.array([x['ancestros_despues'] for x in diag]);results=[]
 for seg,sl in [('inicio',slice(0,61)),('medio',slice(600,1200)),('final',slice(3721,4321)),('global',slice(None))]:
  yy=tp[sl];err=pf[sl]-yy;P=r[sl,8];lo=r[sl,17];hi=r[sl,18];kk=kf[sl]
  results.append(dict(particulas=n,modo=mode,semilla_pf=pfseed,segmento=seg,rmse=float(np.sqrt(np.mean(err**2))),sesgo=float(err.mean()),cobertura=float(np.mean((lo<=yy)&(yy<=hi))),ancho=float(np.mean(hi-lo)),var_pf=float(v[sl].mean()),var_kf=float(P.mean()),razon_var=float(np.mean(v[sl]/P)),diferencia_media_kf=float(np.sqrt(np.mean((pf[sl]-kk)**2))),cobertura_kf=float(np.mean(np.abs(kk-yy)<=1.96*np.sqrt(P))),rmse_kf=float(np.sqrt(np.mean((kk-yy)**2))),neff=float(r[sl,19].mean()),frecuencia_remuestreo=float(r[sl,21].mean()),ancestros_medio=float(anc[sl].mean()),ancestros_final=int(anc[-1]),tiempo_us=float(elapsed/len(r)*1e6)))
 return results

def main():
 seeds=[int(z) for z in os.environ['SEMILLAS_PF'].split(',')]
 for seed in seeds:
  data,truth=crear(seed,4321);rows=[]
  for n in (200,1000):
   for mode in ('original','orden_tp'):
    for row in evaluar(data,truth,n,930000+seed,mode):rows.append(dict(semilla=seed,replica=0,**row))
  if seed<=2105:
   for n in (5000,10000):
    for row in evaluar(data,truth,n,930000+seed,'original'):rows.append(dict(semilla=seed,replica=0,**row))
  if seed==2101:
   for rep in range(1,5):
    for n in (200,1000):
     for mode in ('original','orden_tp'):
      for row in evaluar(data,truth,n,930000+seed+rep*10000,mode):rows.append(dict(semilla=seed,replica=rep,**row))
  with (OUT/f'gauss_{seed}.csv').open('w',newline='',encoding='utf-8') as f:
   w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
  print(seed,'terminado',len(rows),'filas',flush=True)
if __name__=='__main__':main()
