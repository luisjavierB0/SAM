"""Control gaussiano: metodos x umbrales, posterior y genealogia."""
import csv,os,time
from pathlib import Path
import numpy as np
from consistencia import crear
from estudio_remuestreo import construir
P=Path(__file__).resolve().parent/'resultados'/'remuestreo_avanzado';P.mkdir(parents=True,exist_ok=True)
METODOS=('sistematico','estratificado','residual','residual_estratificado')

def evaluar(m,v,n,seed,metodo,umbral):
 diag=[];t=time.perf_counter();r=construir(metodo,umbral)(m,n,seed,diagnosticos=diag);elapsed=time.perf_counter()-t
 if not np.isfinite(r[:,[3,8,15,17,18,19,20,21]]).all():raise FloatingPointError('Salida no finita')
 assert np.max(np.abs(r[:,20]-1))<1e-10 and np.all((r[:,19]>=1-1e-8)&(r[:,19]<=n+1e-8))
 assert np.array_equal(r[:,21].astype(bool),(r[:,1]>0)&(r[:,19]<n*umbral))
 tp=v[:,1];err=r[:,15]-tp;sig=np.sqrt(r[:,8]);var=np.array([x['var_tp'] for x in diag]);anc=np.array([x['ancestros_despues'] for x in diag])
 return dict(rmse=float(np.sqrt(np.mean(err**2))),sesgo=float(err.mean()),cobertura=float(np.mean((r[:,17]<=tp)&(tp<=r[:,18]))),ancho=float(np.mean(r[:,18]-r[:,17])),var_pf=float(var.mean()),var_kf=float(r[:,8].mean()),ratio_var=float(np.mean(var/r[:,8])),rms_pf_kf=float(np.sqrt(np.mean((r[:,15]-r[:,3])**2))),rmse_kf=float(np.sqrt(np.mean((r[:,3]-tp)**2))),cobertura_kf=float(np.mean(np.abs(r[:,3]-tp)<=1.96*sig)),neff=float(r[:,19].mean()),frecuencia=float(r[:,21].mean()),ancestros_final=int(anc[-1]),ancestros_medio=float(anc.mean()),tiempo_us=elapsed/len(r)*1e6)

def main():
 seeds=[int(x) for x in os.environ['REMUESTREO_SEEDS'].split(',')]
 for seed in seeds:
  m,v=crear(seed,4321);rows=[]
  for n in (200,1000):
   for metodo in METODOS:
    for umbral in (.25,.5,.75):
     z=evaluar(m,v,n,960000+seed,metodo,umbral);rows.append(dict(semilla=seed,replica=0,n=n,metodo=metodo,umbral=umbral,**z))
   print(seed,'n',n,'completado',flush=True)
  if seed<=3105:
   z=evaluar(m,v,5000,960000+seed,'sistematico',.5);rows.append(dict(semilla=seed,replica=0,n=5000,metodo='sistematico',umbral=.5,**z))
  with (P/f'gauss_{seed}.csv').open('w',newline='',encoding='utf-8') as f:
   w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
  print(seed,'terminado',len(rows),flush=True)
if __name__=='__main__':main()
