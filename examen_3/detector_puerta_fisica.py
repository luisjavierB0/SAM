"""Candidato diagnostico causal: la innovacion actual decide el modo futuro."""
import numpy as np
from estimadores import X0,P0,Q,R,H,discretizar

def detectar(mediciones):
    x=X0.copy();P=P0.copy();modo=0;duracion=0;out=[];traza=[]
    for k,fila in enumerate(mediciones):
        if k:
            prev=mediciones[k-1];F,B=discretizar(modo)
            u=np.array([float(prev['q_frio_W']),float(prev['T_amb_C'])])
            xp=F@x+B@u;Pp=F@P@F.T+Q
        else:xp=x.copy();Pp=P.copy()
        z=np.array([float(fila[c]) if fila[c]!='' else np.nan for c in ('T_RTD_C','T_NTC_C','T_pared_C')]);ok=np.isfinite(z)
        air=ok[:2];score=np.nan;umbral=np.nan
        if ok.any():
            h=H[ok];r=R[np.ix_(ok,ok)];innov=z[ok]-h@xp;S=h@Pp@h.T+r
            gain=np.linalg.solve(S,h@Pp).T;x=xp+gain@innov
            A=np.eye(3)-gain@h;P=A@Pp@A.T+gain@r@gain.T;P=(P+P.T)/2
            if air.any():
                ix=np.flatnonzero(air);r_air=R[np.ix_(ix,ix)];precision=np.linalg.solve(r_air,np.ones(len(ix)));w=precision/precision.sum()
                score=float(w@(z[ix]-xp[0]));sigma=float(np.sqrt(Pp[0,0]+w@r_air@w))
                # Umbral 3-sigma: reduce disparos por ruido; decision afecta solo al siguiente intervalo.
                umbral=3*sigma
        else:x=xp;P=Pp
        if fila['puerta_conocida']!='':
            modo=int(fila['puerta_conocida']);duracion=duracion+1 if modo else 0
        elif not air.any():
            modo=0;duracion=0  # Sin aire observable no se presume una apertura.
        elif modo==0:
            if score>umbral:modo=1;duracion=1
        else:
            duracion+=1
            if (duracion>=2 and score< -umbral) or duracion>=9:modo=0;duracion=0
        out.append(dict(fila,puerta_conocida=str(modo)))
        traza.append((modo,score,umbral,duracion))
    return out,np.asarray(traza)
