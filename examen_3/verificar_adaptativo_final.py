import hashlib,json
import numpy as np
from campana import ROOT
from consistencia import crear
from estimadores import filtrar
from calibracion_adaptativa import indicadores,amplitud
P=ROOT/'resultados/adaptativo'
def main():
 man=json.loads((P/'manifiesto_congelado.json').read_text(encoding='utf8'))
 for name,digest in man.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
 cfg=json.loads((P/'parametros_adaptativos.json').read_text(encoding='utf8'));sets=[set(cfg[k]) for k in ('semillas_desarrollo','semillas_calibracion','semillas_prueba')];assert all(not sets[i]&sets[j] for i in range(3) for j in range(i))
 m,_=crear(550001,130)
 for x in m:x['puerta_conocida']=''
 aa=filtrar(m,200,13);bb=filtrar(m,1000,13);ref=indicadores(m,aa,bb)
 changed=[dict(x) for x in m]
 for row in changed[81:]:
  row['T_RTD_C']='15';row['T_NTC_C']='-70';row['T_pared_C']='3';row['T_amb_C']='80';row['q_frio_W']='100';row['puerta_conocida']='1';row['T_producto_C']='-900';row['puerta_real']='1'
 a=filtrar(changed,200,13);b=filtrar(changed,1000,13);assert np.array_equal(ref[:81],indicadores(changed,a,b)[:81])
 old=json.loads((ROOT/'resultados/balance_intervalos/parametros_calibrados.json').read_text(encoding='utf8'))
 for name in ('KF','PF-200','PF-1000'):assert cfg['metodos'][name]['fijo']==old['niveles'][name.replace('-','')]['95']
 for phase,count in [('desarrollo',80),('calibracion',120),('prueba',120)]:assert len(list(P.glob(f'filtrado_{phase}_*.npz')))==count
 print('Manifiesto, semillas disjuntas, futuro adversario, q95 exactos y 320 trayectorias-escenario: aprobados')
if __name__=='__main__':main()
