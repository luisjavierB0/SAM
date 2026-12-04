"""Audita resultados versionados y contenido congelado sin depender de CRLF ni NPZ."""
import csv,json,math,statistics,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'examen_3'))
from campana import alarmas
p=R/'examen_3/resultados/robusto';config=json.loads((p/'parametros_congelados.json').read_text(encoding='utf8'));manifest=json.loads((p/'manifiesto.json').read_text(encoding='utf8'))
for name in manifest:
 path='examen_3/'+name
 frozen=subprocess.check_output(['git','show','60233e5:'+path],cwd=R)
 actual=(R/path).read_bytes().replace(b'\r\n',b'\n')
 assert actual==frozen.replace(b'\r\n',b'\n'),f'Contenido distinto de 60233e5: {path}'
rows=list(csv.DictReader((p/'metricas_por_trayectoria.csv').open(encoding='utf8')));summary=list(csv.DictReader((p/'resumen_por_escenario.csv').open(encoding='utf8')))
assert len(rows)==4320 and len(summary)==108
for x in summary:
 group=[r for r in rows if all(r[k]==x[k] for k in ('escenario','metodo','segmento','estrategia'))];assert len(group)==40 and len({r['semilla'] for r in group})==40
 for field in ('cobertura','rmse','sesgo','ancho_medio','ancho_p95','fraccion_le2','tiempo_us_muestra'):
  column=field+'_media' if field!='cobertura' else 'cobertura_media';assert math.isclose(statistics.mean(float(r[field]) for r in group),float(x[column]),rel_tol=1e-11,abs_tol=1e-11),(x['metodo'],field)
 assert math.isclose(statistics.stdev(float(r['cobertura']) for r in group),float(x['cobertura_sd']),rel_tol=1e-11,abs_tol=1e-11)
 assert math.isclose(max(float(r['ancho_maximo']) for r in group),float(x['ancho_maximo']),abs_tol=1e-11)
 assert math.isclose(sum(float(r['cobertura'])>=.95 for r in group)/40,float(x['trayectorias_cobertura_ge95']),abs_tol=1e-11)
for x in rows:assert int(x['fallas_numericas'])==0
assert len(set(config['semillas_prueba']))==40 and len(set(config['semillas_calibracion']))==40 and not set(config['semillas_prueba'])&set(config['semillas_calibracion'])
for v in config['metodos'].values():assert v['robusto']>=max(v['anterior'],*v['q95_por_escenario'].values())
import numpy as np
z=alarmas(np.array([-25.,-14.,-51.,-14.]),np.array([-50.,-15.1,-52.,-14.]),np.array([-15.,-14.,-50.1,-13.]))
assert z['falsas_alarmas_muestras']==0 and z['omisiones_muestras']==0 and z['indeterminadas_muestras']==1 and z['episodios_reales']==3 and z['demoras_s']==[None,0,0]
print('Contenido Git congelado, semillas, 4320 filas, 108 resúmenes y límites de alarma: aprobados')
