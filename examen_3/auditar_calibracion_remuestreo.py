"""Audita Q/R y calibracion E2 con verdad usada solo para diagnostico."""
import csv,json
from pathlib import Path
import numpy as np
from campana import ROOT,leer
from estimadores import P0,Q,R,discretizar
P=ROOT/'resultados'/'remuestreo_avanzado'

def main():
 means=[];errors=[];w_known=[];w_hidden=[]
 for seed in range(501,506):
  m=leer(ROOT/f'datos/nominal_{seed}_mediciones.csv');v=leer(ROOT/f'datos/nominal_{seed}_verdad.csv')
  x=np.array([[float(z[k]) for k in ('T_aire_C','T_producto_C','T_pared_C')] for z in v]);z=np.array([[float(a[k]) for k in ('T_RTD_C','T_NTC_C','T_pared_C')] for a in m]);err=z-x[:,[0,0,2]];means.append(err.mean(axis=0));errors.append(err)
  know=[];hidden=[]
  for k in range(1,len(x)):
   prev=m[k-1];u=np.array([float(prev['q_frio_W']),float(prev['T_amb_C'])])
   for d,out in [(int(prev['puerta_conocida']),know),(0,hidden)]:
    F,B=discretizar(d);out.append(x[k]-F@x[k-1]-B@u)
  w_known.append(np.array(know));w_hidden.append(np.array(hidden))
 means=np.array(means);center=np.concatenate([x-x.mean(axis=0) for x in errors]);cov=np.cov(center,rowvar=False)
 out={'semillas':list(range(501,506)),'P0_C2':P0.tolist(),'Q_por_10s_C2':Q.tolist(),'R_C2':R.tolist(),'medias_error_por_trayectoria_C':means.tolist(),'varianza_medias_C2':means.var(axis=0,ddof=1).tolist(),'covarianza_ruido_centrada_C2':cov.tolist(),'correlacion_centrada':(cov/np.sqrt(np.outer(np.diag(cov),np.diag(cov)))).tolist(),'sesgo_pared_uniforme_var_C2':.3**2/3}
 for name,sets in [('puerta_conocida',w_known),('puerta_oculta',w_hidden)]:
  a=np.concatenate(sets);lag=[]
  for j in range(3):lag.append(float(np.corrcoef(np.concatenate([z[:-1,j] for z in sets]),np.concatenate([z[1:,j] for z in sets]))[0,1]))
  out[name]={'media_C_por_paso':a.mean(axis=0).tolist(),'desviacion_C_por_paso':a.std(axis=0).tolist(),'lag1':lag}
 with (ROOT.parent/'modelo_termico/resultados/campana/validacion_banos_800.csv').open(newline='',encoding='utf-8') as f:val=list(csv.DictReader(f))
 out['calibracion_e2']={}
 for sensor in ('RTD','NTC'):
  out['calibracion_e2'][sensor]={}
  for estado in ('nominal','calibrado'):
   a=np.array([float(z['rmse_C']) for z in val if z['sensor']==sensor and z['estado']==estado]);assert len(a)==800
   out['calibracion_e2'][sensor][estado]={'trayectorias':len(a),'raiz_media_cuadrados_rmse_C':float(np.sqrt(np.mean(a*a)))}
 (P/'auditoria_calibracion.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8')
 print(json.dumps(out,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
