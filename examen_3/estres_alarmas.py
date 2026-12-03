"""Estrés NO oficial: fallo de refrigeración completo durante las 12 h, semilla 909."""
import csv
import importlib.util
import json
import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
from campana import alarmas
from estimadores import filtrar
sys.path.insert(0,str(ROOT.parent/'modelo_termico'))
spec=importlib.util.spec_from_file_location('gemelo_campana',ROOT.parent/'modelo_termico'/'campana.py')
gemelo=importlib.util.module_from_spec(spec);spec.loader.exec_module(gemelo)
simular=gemelo.simular

OUT=ROOT/'resultados'/'cierre'/'estres'


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    d=simular([909],traza=True,inicio_falla=0,fin_falla=43200)
    m=[];v=[]
    for k in range(4321):
        a,p,w=d['estados'][2,0,k];t=k*10
        m.append({'t_s':t,'q_frio_W':d['potencias'][2,0,k],'T_amb_C':d['ambiente'][0],
                  'T_RTD_C':a+float(d['errores'][2,0,0,k]),'T_NTC_C':a+float(d['errores'][2,1,0,k]),
                  'T_pared_C':w+float(d['pared_error'][2,0,k]),'puerta_conocida':''})
        v.append({'t_s':t,'Ta_C':a,'Tp_C':p,'Tw_C':w,'puerta_real':int(d['puertas_muestra'][0,k])})
    for nombre,filas in [('mediciones',m),('verdad',v)]:
        with (OUT/f'{nombre}.csv').open('w',newline='',encoding='utf-8') as f:
            wr=csv.DictWriter(f,fieldnames=filas[0].keys());wr.writeheader();wr.writerows(filas)
    # Simulación crea la verdad; los filtros reciben exclusivamente observaciones serializadas.
    with (OUT/'mediciones.csv').open(newline='',encoding='utf-8') as f:mediciones=list(csv.DictReader(f))
    r=filtrar(mediciones,200,900909);r2=filtrar(mediciones,1000,900909)
    np.savez_compressed(OUT/'estimaciones.npz',pf200=r,pf1000=r2)
    with (OUT/'verdad.csv').open(newline='',encoding='utf-8') as f:verdad=list(csv.DictReader(f))
    tp=np.array([float(x['Tp_C']) for x in verdad]);t=np.arange(len(tp))*10;sigma=np.sqrt(r[:,8])
    metodos={'KF':(r[:,3]-1.96*sigma,r[:,3]+1.96*sigma),'PF200':(r[:,17],r[:,18]),'PF1000':(r2[:,17],r2[:,18])}
    fuera=(tp<-50)|(tp>-15);inicio=int(t[np.flatnonzero(fuera)[0]]) if fuera.any() else None
    res={'tipo':'ESTRES NO OFICIAL: falla 0–12 h','semilla':909,'inicio_excursion_s':inicio,'max_Tp_C':float(tp.max()),'muestras_fuera':int(fuera.sum()),'metodos':{}}
    for nombre,(lo,hi) in metodos.items():
        al=alarmas(tp,lo,hi); dentro=(lo>=-50)&(hi<=-15);f=(lo>-15)|(hi<-50);ind=~(dentro|f)
        res['metodos'][nombre]=al|{'dentro_muestras':int(dentro.sum()),'fuera_confirmado_muestras':int(f.sum()),'indeterminado_muestras':int(ind.sum()),
            'indeterminadas_con_verdad_fuera':int((ind&fuera).sum()),'duracion_fuera_aprox_s':int(fuera.sum()*10)}
    (OUT/'resumen.json').write_text(json.dumps(res,indent=2,ensure_ascii=False),encoding='utf-8')
    fig,axes=plt.subplots(3,1,figsize=(10,8),sharex=True,constrained_layout=True)
    for ax,(nombre,(lo,hi)) in zip(axes,metodos.items()):
        ax.plot(t/3600,tp,label='Tp verdadera',lw=1);ax.fill_between(t/3600,lo,hi,alpha=.35,label='Intervalo 95 %');ax.axhline(-15,color='red',ls='--',label='Límite')
        ax.set_ylabel('°C');ax.set_title(nombre);ax.grid(alpha=.3);ax.legend(fontsize=7)
    axes[-1].set_xlabel('Tiempo (h)');fig.suptitle('Prueba de estrés independiente, no oficial')
    fig.savefig(OUT/'estres_alarmas.png',dpi=150);plt.close(fig)
    print(json.dumps(res,indent=2,ensure_ascii=False))


if __name__=='__main__':main()
