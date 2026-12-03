"""Aísla contribución de puerta y correlaciones usando únicamente desarrollo."""
import json
import numpy as np
from scipy.stats import multivariate_normal
from campana import ROOT,leer
from estimadores import Q,R,P0,discretizar,filtrar

OUT=ROOT/'resultados'/'optimizacion'


def main():
    cor=json.loads((ROOT/'resultados/cierre/diagnostico_desarrollo.json').read_text(encoding='utf-8'))
    cov=np.array(cor['medicion']['covarianza_centrada_trayectoria_C2']);co=cov/np.sqrt(np.outer(np.diag(cov),np.diag(cov)))
    diferencias=[];residuos=[];por=[]
    for seed in range(101,106):
        m=leer(ROOT/f'datos/nominal_{seed}_mediciones.csv');v=leer(ROOT/f'datos/nominal_{seed}_verdad.csv')
        assert np.allclose([float(v[0][k]) for k in ('T_aire_C','T_producto_C','T_pared_C')],[-25,-25,-20.45])
        d=[];base=[]
        for k in range(1,len(m)):
            prev=m[k-1];x=np.array([float(v[k-1][name]) for name in ('T_aire_C','T_producto_C','T_pared_C')])
            xn=np.array([float(v[k][name]) for name in ('T_aire_C','T_producto_C','T_pared_C')]);u=np.array([float(prev['q_frio_W']),float(prev['T_amb_C'])])
            F1,B1=discretizar(int(prev['puerta_conocida']));F0,B0=discretizar(0)
            base.append((xn-F1@x-B1@u)[0]);d.append((F1@x+B1@u-F0@x-B0@u)[0])
        d=np.array(d);base=np.array(base);diferencias.append(d);residuos.append(base)
        por.append({'semilla':seed,'varianza_puerta_C2':float(d.var()),'media_puerta_C':float(d.mean()),
                    'cov_puerta_y_residuo':float(np.cov(d,base,ddof=1)[0,1])})
    var=float(np.mean([x['varianza_puerta_C2'] for x in por]));esperado=.0063613184687512465
    assert abs(var-esperado)<1e-12
    F,B=discretizar(0,10);F20,B20=discretizar(0,20);assert np.allclose(F20,F@F) and np.allclose(B20,(np.eye(3)+F)@B)
    err=np.array([[.1,-.3,.5],[-.2,.15,-.05]]);log=-.5*np.sum(err**2/np.diag(R),axis=1);ref=multivariate_normal.logpdf(err,mean=np.zeros(3),cov=R)
    assert np.allclose(log-log[0],ref-ref[0])
    resultado={'P0':P0.tolist(),'Q_por_10s_C2':Q.tolist(),'R_C2':R.tolist(),
      'correlacion_instrumental_centrada':co.tolist(),'var_puerta_media_C2':var,'Q_aire_oculta_C2':float(Q[0,0]+var),
      'hipotesis':'delta de predicción puerta conocida menos cerrada sobre el mismo estado; media de varianzas por trayectoria; aproximación blanca pese a correlación temporal',
      'por_trayectoria':por,'q_teorica_puerta_C2':float((55/7255)*(1-55/7255)*(12*50*10/6000)**2)}
    OUT.mkdir(exist_ok=True);(OUT/'diagnostico_fuentes.json').write_text(json.dumps(resultado,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(resultado,indent=2,ensure_ascii=False));print('Semigrupo F/B y verosimilitud relativa: aprobados')


if __name__=='__main__':main()
