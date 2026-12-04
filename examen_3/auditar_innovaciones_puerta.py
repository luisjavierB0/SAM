"""Innovaciones y NIS por segmento usando solo entradas observables."""
import csv,json,sys
import numpy as np
from campana import ROOT,leer,estable
from estimadores import filtrar,discretizar,H,Q,R,P0
from evaluar_optimizacion import matriz
from detector_puerta_fisica import detectar

def main(grupo):
 rows=[];seeds=range(501,506) if grupo=='desarrollo' else range(601,606)
 for seed in seeds:
  for case in ('nominal','puerta_oculta','perdida','falla'):
   m=leer(ROOT/f'datos/{case}_{seed}_mediciones.csv');c,_=detectar(m)
   for mode in ('original','detector'):
    d=m if mode=='original' else c;r=filtrar(d,2,900000+seed);ns=np.full(len(d),np.nan)
    for k in range(len(d)):
     ok=np.isfinite(r[k,11:14])
     if not ok.any():continue
     if k==0:pred=P0
     else:
      prev=d[k-1];door=int(prev['puerta_conocida']) if prev['puerta_conocida'] else 0;F,_=discretizar(door);pred=F@matriz(r[k-1])@F.T+Q
     h=H[ok];s=h@pred@h.T+R[np.ix_(ok,ok)];e=r[k,11:14][ok];ns[k]=e@np.linalg.solve(s,e)
    events=json.loads((ROOT/f'datos/{case}_{seed}_parametros_verdad.json').read_text(encoding='utf-8'))['eventos_puerta'];stable=estable(np.arange(len(d))*10,events)
    for name,mask in [('global',np.ones(len(d),bool)),('estable',stable)]:
     inn=r[:,11];valid=np.isfinite(inn)&mask;pair=valid[1:]&valid[:-1]
     rows.append(dict(seed=seed,escenario=case,modo=mode,segmento=name,nis=float(np.nanmean(ns[mask])),innov_rtd_media=float(inn[valid].mean()),innov_rtd_lag1=float(np.corrcoef(inn[:-1][pair],inn[1:][pair])[0,1])))
   print(grupo,seed,case,flush=True)
 with (ROOT/f'resultados/puerta_fisica/innovaciones_{grupo}.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else 'desarrollo')
