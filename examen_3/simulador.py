"""Exporta observaciones y verdad por separado usando el gemelo de la campaña E2."""
import argparse
import csv
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ/'modelo_termico'))
from campana import simular, preparar

DESTINO = Path(__file__).resolve().parent/'datos'


def exportar(seed=101, destino=DESTINO):
    destino=Path(destino);destino.mkdir(parents=True,exist_ok=True)
    d=simular([seed],traza=True)
    _, _, _, instrumentos, _, _=preparar([seed])
    for escenario, indice in [('nominal',0),('puerta_oculta',0),('perdida',0),('falla',2)]:
        mediciones=[];verdad=[]
        for k in range(4321):
            t=10*k; x=d['estados'][indice,0,k]; aire,producto,pared=x
            puerta=int(d['puertas_muestra'][0,k])
            rt=aire+float(d['errores'][indice,0,0,k]);nt=aire+float(d['errores'][indice,1,0,k])
            zw=pared+float(d['pared_error'][indice,0,k]);falta=escenario=='perdida' and 21600<=t<22200
            mediciones.append([t,d['potencias'][indice,0,k],d['ambiente'][0],*(['']*3 if falta else [rt,nt,zw]),puerta if escenario=='nominal' else ''])
            verdad.append([t,aire,producto,pared,puerta])
        for sufijo,campos,filas in [('mediciones',['t_s','q_frio_W','T_amb_C','T_RTD_C','T_NTC_C','T_pared_C','puerta_conocida'],mediciones),('verdad',['t_s','T_aire_C','T_producto_C','T_pared_C','puerta_real'],verdad)]:
            with (destino/f'{escenario}_{seed}_{sufijo}.csv').open('w',newline='',encoding='utf-8') as f:
                w=csv.writer(f);w.writerow(campos);w.writerows(filas)
        with (destino/f'{escenario}_{seed}_parametros_verdad.json').open('w',encoding='utf-8') as f:
            json.dump({'semilla':seed,'parametros_termicos':dict(zip(['Ca','Cp','Cw','Gaw','Gap','Gwe','Gs','Gd'],d['parametros'][0].tolist())),
                       'ambiente_C':float(d['ambiente'][0]),'instrumentacion':instrumentos[0],'eventos_puerta':d['puertas'][0]},f,indent=2,ensure_ascii=False)
    print(f'Cuatro escenarios, semilla {seed}, 4321 muestras -> {destino}')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--seed',type=int,default=101);parser.add_argument('--out',type=Path,default=DESTINO)
    args=parser.parse_args();exportar(args.seed,args.out)
