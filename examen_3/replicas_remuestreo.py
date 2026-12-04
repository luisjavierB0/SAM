"""Replicas independientes de PF sobre la misma observacion gaussiana."""
import csv,json,os
from consistencia import crear
from gauss_remuestreo_avanzado import P,evaluar

def main():
 seed=int(os.environ['SEMILLA_REPLICA']);sel=json.loads((P/'preseleccion.json').read_text(encoding='utf-8'))['preseleccion'];configs=[{'metodo':'sistematico','umbral':.5}]+sel
 m,v=crear(seed,4321);rows=[]
 for cfg in configs:
  for n in (200,1000):
   for rep in (1,2):
    z=evaluar(m,v,n,960000+seed+10000*rep,cfg['metodo'],float(cfg['umbral']))
    rows.append(dict(semilla=seed,replica=rep,n=n,metodo=cfg['metodo'],umbral=cfg['umbral'],**z))
  print(seed,cfg['metodo'],cfg['umbral'],'terminado',flush=True)
 with (P/f'replicas_{seed}.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
