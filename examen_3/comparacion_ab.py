"""Comparación diagnóstica E3 entre gemelo propio y simulador oficial."""
import csv
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from estimadores import P0,Q,R,filtrar
from campana import leer

ROOT=Path(__file__).resolve().parent
SALIDA=ROOT/'resultados'/'diagnostico_ab'
REFERENCIA=ROOT.parent/'EXAMEN 3'/'simulador_referencia_examen_3.py'
CAMPOS=('t_s','q_frio_W','T_amb_C','T_RTD_C','T_NTC_C','T_pared_C','puerta_conocida')


def adaptar(filas,escenario):
    salida=[]
    for fila in filas:
        if not all(k in fila for k in CAMPOS):raise ValueError('Falta una columna observable')
        observable={k:fila[k] for k in CAMPOS}
        d=observable['puerta_conocida']
        if escenario=='nominal':
            if d=='' or float(d) not in (0.,1.):raise ValueError('Puerta conocida inválida')
            observable['puerta_conocida']=str(int(float(d)))
        elif d!='':raise ValueError('La puerta oculta no debe llegar al estimador')
        salida.append(observable)
    return salida


def mascara_estable(verdad):
    """Primer cero tras puerta abierta inicia 600 s, conservador al muestreo de 10 s."""
    cierre=0.;abierta=False;salida=[]
    for fila in verdad:
        t=float(fila['t_s']); d=float(fila['puerta_real'])
        if d not in (0.,1.):raise ValueError('Puerta real inválida')
        if d==1: abierta=True
        elif abierta: cierre=t;abierta=False
        salida.append(not abierta and t-cierre>=600.)
    return np.asarray(salida,dtype=bool)


def metrica(y,lo,hi,tp,mask):
    if not np.all(np.isfinite(y)) or not np.all(np.isfinite(lo)) or not np.all(np.isfinite(hi)):
        raise FloatingPointError('Estimación no finita')
    if np.any(lo>hi) or not mask.any():raise ValueError('Intervalo o segmento inválido')
    error=y[mask]-tp[mask]
    return {'muestras':int(mask.sum()),'rmse_C':float(np.sqrt(np.mean(error**2))),'sesgo_C':float(error.mean()),
            'ancho95_C':float(np.mean(hi[mask]-lo[mask])),
            'cobertura95':float(np.mean((lo[mask]<=tp[mask])&(tp[mask]<=hi[mask])))}


def escribir_csv(path,filas):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(filas[0]));w.writeheader();w.writerows(filas)


def main():
    SALIDA.mkdir(parents=True,exist_ok=True)
    oficial=SALIDA/'datos_oficiales';oficial.mkdir(exist_ok=True)
    copia_P0=P0.copy();copia_Q=Q.copy();copia_R=R.copy()
    esperado_P0=np.diag([.01,.01,.01]);esperado_Q=np.diag(np.array([.05,.005,.01])**2);esperado_R=np.diag(np.array([.153,.353,.266])**2)
    assert np.array_equal(P0,esperado_P0) and np.array_equal(Q,esperado_Q) and np.array_equal(R,esperado_R)
    # Secuencia cerrada sintética: primera muestra cerrada tras la apertura + 600 s.
    artificial=[{'t_s':str(i*10),'puerta_real':'1' if 70<=i<=72 else '0'} for i in range(140)]
    temporal=mascara_estable(artificial);assert temporal[60] and not temporal[132] and temporal[133]
    detalles=[];logs=[]
    for seed in range(101,106):
        for escenario in ('nominal','puerta_oculta'):
            proc=subprocess.run([sys.executable,str(REFERENCIA),'--seed',str(seed),'--scenario',escenario,'--out',str(oficial),'--dt','1'],
                                capture_output=True,text=True,check=True)
            logs.append(proc.stdout.strip()); print('Simulador oficial:',proc.stdout.strip(),flush=True)
            m_ref=adaptar(leer(oficial/f'{escenario}_{seed}_mediciones.csv'),escenario)
            m_pro=adaptar(leer(ROOT/f'datos/{escenario}_{seed}_mediciones.csv'),escenario)
            assert len(m_ref)==len(m_pro)==4321
            assert all(float(a['t_s'])==float(b['t_s'])==10*i for i,(a,b) in enumerate(zip(m_ref,m_pro)))
            # El filtrado recibe exclusivamente m_ref, limitado a la lista observable.
            pf200=filtrar(m_ref,n=200,semilla=900000+seed)
            pf1000=filtrar(m_ref,n=1000,semilla=900000+seed)
            if not np.array_equal(pf200[:,:14],pf1000[:,:14],equal_nan=True):raise AssertionError('KF incoherente')
            for z,n in ((pf200,200),(pf1000,1000)):
                if np.max(np.abs(z[:,20]-1))>1e-10 or not np.isfinite(z[:,[3,8,15,17,18,19,20]]).all():raise FloatingPointError('Filtro numéricamente inválido')
                if np.any(z[:,19]<1-1e-8) or np.any(z[:,19]>n+1e-6):raise ValueError('Neff inválido')
            np.savez_compressed(SALIDA/f'oficial_{escenario}_{seed}_estimaciones.npz',pf200=pf200,pf1000=pf1000)
            with np.load(ROOT/f'resultados/cierre/{escenario}_{seed}_estimaciones.npz') as f:
                propio200=f['pf200'].copy();propio1000=f['pf1000'].copy()
            # Verificar que el archivo propio proviene del mismo algoritmo y configuración actuales.
            reproducido=filtrar(m_pro[:80],n=200,semilla=900000+seed)
            if not np.array_equal(reproducido,propio200[:80],equal_nan=True):raise AssertionError('Estimación propia no reproducible')
            # Los archivos de verdad se abren únicamente después de guardar y verificar las estimaciones.
            for fuente,est,truth in [('propio',(propio200,propio1000),ROOT/f'datos/{escenario}_{seed}_verdad.csv'),
                                     ('oficial',(pf200,pf1000),oficial/f'{escenario}_{seed}_verdad.csv')]:
                v=leer(truth);assert len(v)==4321
                assert all(float(x['t_s'])==10*i for i,x in enumerate(v))
                tp=np.array([float(x['T_producto_C']) for x in v]);stable=mascara_estable(v)
                a,b=est;sigma=np.sqrt(a[:,8])
                metodos={'KF':(a[:,3],a[:,3]-1.96*sigma,a[:,3]+1.96*sigma),
                         'PF200':(a[:,15],a[:,17],a[:,18]),'PF1000':(b[:,15],b[:,17],b[:,18])}
                for metodo,(y,lo,hi) in metodos.items():
                    for segmento,mask in [('completa',np.ones(len(tp),dtype=bool)),('estable',stable)]:
                        detalles.append({'fuente':fuente,'escenario':escenario,'semilla':seed,'metodo':metodo,'segmento':segmento,**metrica(y,lo,hi,tp,mask)})
            assert np.array_equal(P0,copia_P0) and np.array_equal(Q,copia_Q) and np.array_equal(R,copia_R)
            print('Comparación verificada:',seed,escenario,flush=True)
    escribir_csv(SALIDA/'detalle_por_trayectoria.csv',detalles)
    resumen=[]
    for escenario in ('nominal','puerta_oculta'):
        for metodo in ('KF','PF200','PF1000'):
            for segmento in ('completa','estable'):
                for fuente in ('propio','oficial'):
                    x=[r for r in detalles if r['escenario']==escenario and r['metodo']==metodo and r['segmento']==segmento and r['fuente']==fuente]
                    assert len(x)==5
                    fila={'escenario':escenario,'metodo':metodo,'segmento':segmento,'fuente':fuente,'trayectorias':len(x),'muestras':sum(z['muestras'] for z in x)}
                    for clave in ('rmse_C','sesgo_C','ancho95_C','cobertura95'):
                        v=np.array([z[clave] for z in x]);fila[clave+'_media']=float(v.mean());fila[clave+'_min']=float(v.min());fila[clave+'_max']=float(v.max())
                    resumen.append(fila)
    escribir_csv(SALIDA/'tabla_ab.csv',resumen)
    (SALIDA/'ejecucion_oficial.log').write_text('\n'.join(logs)+'\n',encoding='utf-8')
    (SALIDA/'configuracion.json').write_text(json.dumps({'semillas':list(range(101,106)),'dt_oficial_s':1,'periodo_s':10,'P0':P0.tolist(),'Q':Q.tolist(),'R':R.tolist(),
       'campos_observables':CAMPOS,'estabilidad':'puerta cerrada al menos 600 s desde primer muestreo cerrado',
       'metrica':'media de métricas por trayectoria; verdad solo después de filtrar',
       'advertencia':'mismas semillas no garantizan iguales sorteos o eventos entre generadores'},indent=2,ensure_ascii=False),encoding='utf-8')
    print('Diagnóstico A/B completo:',len(resumen),'filas; sin fallas',flush=True)


if __name__=='__main__':main()
