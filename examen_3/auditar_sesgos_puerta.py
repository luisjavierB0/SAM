"""Residuos de instrumentacion de desarrollo; verdad solo para auditoria."""
import json
import numpy as np
from campana import ROOT,leer
from estimadores import R

def main():
    medias=[];centrados=[]
    for seed in range(501,506):
        m=leer(ROOT/f'datos/nominal_{seed}_mediciones.csv');v=leer(ROOT/f'datos/nominal_{seed}_verdad.csv')
        e=np.array([[float(a['T_RTD_C'])-float(b['T_aire_C']),float(a['T_NTC_C'])-float(b['T_aire_C']),float(a['T_pared_C'])-float(b['T_pared_C'])] for a,b in zip(m,v)])
        medias.append(e.mean(axis=0));centrados.append(e-e.mean(axis=0))
    medias=np.array(medias);cov=np.cov(np.concatenate(centrados),rowvar=False)
    data={'semillas':list(range(501,506)),'R_C2':R.tolist(),'media_por_trayectoria_C':medias.tolist(),'varianza_entre_medias_C2':medias.var(axis=0,ddof=1).tolist(),'covarianza_centrada_C2':cov.tolist(),'correlacion_centrada':(cov/np.sqrt(np.outer(np.diag(cov),np.diag(cov)))).tolist(),'pared_sesgo_uniforme_var_C2':.3**2/3,'pared_ruido_var_C2':.2**2}
    (ROOT/'resultados'/'puerta_fisica'/'instrumentacion_desarrollo.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    print(json.dumps(data,indent=2))
if __name__=='__main__':main()
