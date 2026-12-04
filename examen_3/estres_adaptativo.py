import csv,importlib.util,json,sys
import numpy as np
from campana import ROOT,alarmas
from estimadores import filtrar
from filtrar_balance_intervalos import batch_mediciones,extract
from calibracion_adaptativa import indicadores,amplitud
sys.path.insert(0,str(ROOT.parent/'modelo_termico'))
spec=importlib.util.spec_from_file_location('gemelo_e2_estres',ROOT.parent/'modelo_termico'/'campana.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
P=ROOT/'resultados/adaptativo';methods=('KF','PF-200','PF-1000')
def main():
 cfg=json.loads((P/'parametros_adaptativos.json').read_text(encoding='utf8'));seeds=[580001,580002,580003];d=g.simular(seeds,traza=True,inicio_falla=0,fin_falla=43200);out=[]
 for i,seed in enumerate(seeds):
  m=batch_mediciones(d,i,'falla');r=filtrar(m,200,1000000+seed);r2=filtrar(m,1000,1000000+seed);feat=indicadores(m,r,r2);post=extract(r,r2)
  y=d['estados'][2,i,:,1];outside=(y< -50)|(y> -15)
  for j,method in enumerate(methods):
   for s in ('posterior','fijo','niveles','normalizado'):
    q=amplitud(feat,method,cfg,s);lo=post[j,1]-q;hi=post[j,2]+q;inside=(lo>=-50)&(hi<=-15);f=(lo> -15)|(hi< -50);ind=~(inside|f)
    out.append({'semilla':seed,'metodo':method,'estrategia':s,**alarmas(y,lo,hi),'dentro_muestras':int(inside.sum()),'fuera_confirmado_muestras':int(f.sum()),'indeterminadas_con_verdad_fuera':int((ind&outside).sum()),'duracion_indeterminada_s':int(ind.sum()*10),'excursion_inicia_s':int(np.flatnonzero(outside)[0]*10) if outside.any() else None})
 (P/'alarmas_estres_independiente.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf8');print('Estrés: ',len(out),'combinaciones; semillas',seeds)
if __name__=='__main__':main()
