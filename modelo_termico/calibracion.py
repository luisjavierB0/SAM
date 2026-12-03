"""Calibración virtual y comparación local frente a 100 realizaciones instrumentales."""
import csv
import json
import math
import random

import matplotlib.pyplot as plt
import numpy as np
from instrumentacion import CARPETA, SIGMAS, cadena, sortear_parametros

CAL = np.array([-40., -30., -20., -10.])
VAL = np.array([-35., -25., -15.])
N = 20
SEED_CAL = 51001
SEED_MC = 52001
NOMINAL = np.array([100., .00385, 10000., 3950., 0., 0.])


def registrar_banos(parametros, temperaturas, rng, n=N):
    """Un error de referencia por baño, compartido por sensores y repeticiones."""
    datos = []
    for temperatura in temperaturas:
        referencia = temperatura + rng.gauss(0, .05)
        for repeticion in range(n):
            valores = [cadena(temperatura + parametros['sesgos_C'][i] + rng.gauss(0, SIGMAS[i]), parametros, sensor)[3]
                       for i, sensor in enumerate(('rtd', 'ntc'))]
            if not all(math.isfinite(x) for x in valores):
                raise ValueError('Medición de baño saturada o inválida')
            datos.append((temperatura, referencia, repeticion, *valores))
    return np.asarray(datos)


def ajustar(datos_cal):
    # La función recibe exclusivamente registros de los cuatro baños de ajuste.
    if set(datos_cal[:, 0]) != set(CAL):
        raise ValueError('Se requieren exclusivamente los cuatro baños de calibración')
    coef = []
    for col in (3, 4):
        # Se usa la media de cada baño para ponderarlos por igual.
        medias = np.array([datos_cal[datos_cal[:, 0] == t, col].mean() for t in CAL])
        referencias = np.array([datos_cal[datos_cal[:, 0] == t, 1].mean() for t in CAL])
        coef.append(np.polyfit(medias, referencias, 1))
    return np.array(coef)


def evaluar(datos, coef):
    resultado = {}
    for i, sensor in enumerate(('RTD', 'NTC')):
        entrada = datos[:, i+3]
        salida = np.polyval(coef[i], entrada)
        errores = {'nominal': entrada-datos[:, 0], 'calibrado': salida-datos[:, 0]}
        resultado[sensor] = {nombre: {'sesgo_C': float(np.mean(e)), 'rmse_C': float(np.sqrt(np.mean(e*e))),
                                      'error_absoluto_max_C': float(np.max(np.abs(e)))} for nombre, e in errores.items()}
    return resultado


def parametros_array(x):
    return {'r0': x[0], 'alpha': x[1], 'r25': x[2], 'beta': x[3], 'sesgos_C': [x[4], x[5], 0.]}


def suave(t, p, canal):
    """Cadena continua para derivadas: igual a la cadena nominal sin redondeo ADC."""
    if canal == 0:
        resistencia = p['r0']*(1+p['alpha']*(t+p['sesgos_C'][0]))
        return (resistencia/100-1)/.00385
    resistencia = p['r25']*math.exp(p['beta']*(1/(t+p['sesgos_C'][1]+273.15)-1/298.15))
    return 1/(1/298.15+math.log(resistencia/10000)/3950)-273.15


def lsb(t, canal):
    # Sensibilidad equivalente de un código cerca de la temperatura nominal.
    p = parametros_array(NOMINAL)
    c = cadena(t, p, ('rtd', 'ntc')[canal])[2]
    from rtd import reconstruir
    from ntc import reconstruir_ntc
    invertir = (reconstruir, reconstruir_ntc)[canal]
    return abs(invertir(c+1)[2] - invertir(c)[2])


def error_local(z, temperatura):
    p = parametros_array(NOMINAL + z[:6])
    refs = CAL + z[6:10]
    ruido_cal = z[10:18].reshape(2, 4)
    ruido_op = z[18:20]
    cuant_cal = z[20:28].reshape(2, 4)
    cuant_op = z[28:30]
    resultado = []
    for canal in range(2):
        entradas = np.array([suave(t, p, canal) for t in CAL]) + ruido_cal[canal] + cuant_cal[canal]
        coef = np.polyfit(entradas, refs, 1)
        operacion = suave(temperatura, p, canal) + ruido_op[canal] + cuant_op[canal]
        resultado.append(np.polyval(coef, operacion) - temperatura)
    return np.array(resultado)


def propagacion(temperatura):
    # Variables independientes; las mismas cuatro referencias entran a ambos canales.
    desv = [100*.001/math.sqrt(3), .00385*.005/math.sqrt(3),
            10000*.001/math.sqrt(3), 3950*.005/math.sqrt(3), .3/math.sqrt(3), .3/math.sqrt(3)]
    desv += [.05]*4 + [SIGMAS[0]/math.sqrt(N)]*4 + [SIGMAS[1]/math.sqrt(N)]*4
    desv += list(SIGMAS[:2])
    desv += [lsb(t, i)/math.sqrt(12*N) for i in range(2) for t in CAL]
    desv += [lsb(temperatura, i)/math.sqrt(12) for i in range(2)]
    desv = np.array(desv)
    cero = np.zeros(len(desv)); J = np.empty((2, len(desv)))
    for i, sigma in enumerate(desv):
        paso = sigma*1e-3
        desplazamiento = np.zeros(len(desv)); desplazamiento[i] = paso
        J[:, i] = (error_local(desplazamiento, temperatura)-error_local(-desplazamiento, temperatura))/(2*paso)
    cov = (J*desv) @ (J*desv).T
    return J, desv, cov


def realizaciones(temperatura, seed=SEED_MC, n=100):
    rng = random.Random(seed)
    errores = []
    for _ in range(n):
        p = sortear_parametros(rng.randrange(2**63))
        coef = ajustar(registrar_banos(p, CAL, rng))
        medicion = [cadena(temperatura+p['sesgos_C'][i]+rng.gauss(0, SIGMAS[i]), p, sensor)[3]
                    for i, sensor in enumerate(('rtd', 'ntc'))]
        errores.append([np.polyval(coef[i], medicion[i])-temperatura for i in range(2)])
    return np.array(errores)


def main():
    p = sortear_parametros()
    rng = random.Random(SEED_CAL)
    cal = registrar_banos(p, CAL, rng)
    coef = ajustar(cal)
    validacion = registrar_banos(p, VAL, rng)
    with (CARPETA/'banos_calibracion_validacion.csv').open('w', newline='', encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['etapa','bano_verdadero_C','referencia_C','repeticion','rtd_nominal_C','ntc_nominal_C','rtd_calibrada_C','ntc_calibrada_C'])
        for etapa, datos in [('calibracion',cal),('validacion',validacion)]:
            for t, ref, repeticion, rtd, ntc in datos:
                w.writerow([etapa,t,ref,int(repeticion),rtd,ntc,np.polyval(coef[0],rtd),np.polyval(coef[1],ntc)])
    for escenario in ('cerrada','manual','aleatoria'):
        with (CARPETA/f'mediciones_no_ideales_{escenario}.csv').open(newline='',encoding='utf-8') as f: filas=list(csv.DictReader(f))
        for fila in filas:
            fila['rtd_calibrada_C'] = np.polyval(coef[0],float(fila['rtd_temperatura_C']))
            fila['ntc_calibrada_C'] = np.polyval(coef[1],float(fila['ntc_temperatura_C']))
        with (CARPETA/f'mediciones_calibradas_{escenario}.csv').open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=filas[0].keys()); w.writeheader(); w.writerows(filas)
    with (CARPETA/'cerrada.csv').open(newline='',encoding='utf-8') as f:
        estable = next(x for x in csv.DictReader(f) if float(x['tiempo_s']) == 3600.)
    temperatura = float(estable['aire_C'])
    J, desv, cov = propagacion(temperatura)
    mc = realizaciones(temperatura)
    with (CARPETA/'monte_carlo_100.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['realizacion','error_rtd_C','error_ntc_C']);w.writerows((i,*x) for i,x in enumerate(mc,1))
    resumen = {'semilla_calibracion':SEED_CAL, 'semilla_monte_carlo':SEED_MC, 'lecturas_por_bano':N,
               'coeficientes_afines':{s:{'pendiente':float(coef[i,0]),'intercepto_C':float(coef[i,1])} for i,s in enumerate(('RTD','NTC'))},
               'validacion_vs_verdad_simulada':evaluar(validacion,coef),
               'condicion_estable':{'escenario':'puerta cerrada','tiempo_s':3600,'aire_verdadero_C':temperatura},
               'covarianza_analitica_C2':cov.tolist(), 'comparacion':{}}
    for i,s in enumerate(('RTD','NTC')):
        sigma = float(np.sqrt(cov[i,i])); percentiles=np.percentile(mc[:,i],[2.5,97.5])
        resumen['comparacion'][s] = {'analitico':{'sesgo_linealizado_C':float(error_local(np.zeros(30),temperatura)[i]),'desviacion_C':sigma,'intervalo_error_95_C':[-1.96*sigma,1.96*sigma]},
                                   'monte_carlo':{'sesgo_C':float(mc[:,i].mean()),'desviacion_C':float(mc[:,i].std(ddof=1)),'intervalo_error_percentil_95_C':percentiles.tolist()}}
    with (CARPETA/'resumen_calibracion_incertidumbre.json').open('w',encoding='utf-8') as f: json.dump(resumen,f,indent=2,ensure_ascii=False,allow_nan=False)
    fig, axes = plt.subplots(1,2,figsize=(10,4),constrained_layout=True)
    for i,s in enumerate(('RTD','NTC')):
        axes[i].hist(mc[:,i], bins=15, density=True, alpha=.6,label='100 errores simulados')
        sigma=np.sqrt(cov[i,i]); x=np.linspace(-4*sigma,4*sigma,300)
        axes[i].plot(x,np.exp(-x*x/(2*sigma*sigma))/(sigma*np.sqrt(2*np.pi)),label='Aproximación local')
        axes[i].set_title(s);axes[i].set_xlabel('Error de temperatura (°C)');axes[i].legend()
    fig.savefig(CARPETA/'incertidumbre_analitica_monte_carlo.png',dpi=150);plt.close(fig)
    print(json.dumps(resumen,ensure_ascii=False,indent=2))


if __name__ == '__main__': main()
