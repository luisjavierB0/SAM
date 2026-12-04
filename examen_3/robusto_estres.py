"""Estres previamente disponible, comparado sin intervenir en el ajuste."""
import importlib.util,json,sys
import numpy as np
from campana import ROOT,alarmas
from estimadores import filtrar
from filtrar_balance_intervalos import batch_mediciones,extract
sys.path.insert(0,str(ROOT.parent/'modelo_termico'));spec=importlib.util.spec_from_file_location('gemelo_estres_robusto',ROOT.parent/'modelo_termico'/'campana.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
P=ROOT/'resultados/robusto';params=json.loads((P/'parametros_congelados.json').read_text(encoding='utf8'));seeds=[580001,580002,580003];d=g.simular(seeds,traza=True,inicio_falla=0,fin_falla=43200);out=[]
for i,seed in enumerate(seeds):
 m=batch_mediciones(d,i,'falla');a=filtrar(m,200,1000000+seed);b=filtrar(m,1000,1000000+seed);post=extract(a,b);y=d['estados'][2,i,:,1];outside=(y< -50)|(y> -15)
 for j,method in enumerate(('KF','PF-200','PF-1000')):
  for s in ('anterior','robusto'):
   q=params['metodos'][method][s];lo=post[j,1]-q;hi=post[j,2]+q;inside=(lo>=-50)&(hi<=-15);outconfirmed=(lo>-15)|(hi<-50);ind=~(inside|outconfirmed);al=alarmas(y,lo,hi)
   out.append({'semilla':seed,'metodo':method,'estrategia':s,**al,'confirmaciones_correctas':int((outconfirmed&outside).sum()),'indeterminadas_fuera_real':int((ind&outside).sum()),'indeterminadas_duracion_s':int(ind.sum()*10),'fuera_confirmado':int(outconfirmed.sum()),'dentro':int(inside.sum())})
(P/'alarmas_estres.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf8');print('Estres independiente de escenarios oficiales:',len(out),'casos metodo-estrategia')
