# 改題（2026-12-30）：鉛直シリンダーの気体を加熱、ピストンがばねに接するまで定圧、接した後は PS=Mg+ky
import sympy as sp, numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
M,g,S,R,T0,k,L0=sp.symbols('M g S R T_0 k L_0',positive=True)
L0v=R*T0/(M*g)
def run(Mv,gv,Sv,Rv,T0v,kv=None):
    L=Rv*T0v/(Mv*gv); kk=Mv*gv/L if kv is None else kv
    P=lambda h: Mv*gv/Sv+(kk*(h-2*L)/Sv if h>2*L else 0)    # h：ピストンの高さ
    T=lambda h: P(h)*Sv*h/Rv
    hT1=2*L; T1=T(hT1)
    h6=brentq(lambda h:T(h)-6*T0v,2*L,10*L)
    W=quad(lambda h:P(h)*Sv,L,h6,points=[2*L])[0]
    Q=1.5*Rv*(6*T0v-T0v)+W
    Q1=1.5*Rv*(T1-T0v)+quad(lambda h:P(h)*Sv,L,2*L)[0]
    return dict(L=L,T1=T1,Q1=Q1,h6=h6,Q=Q,dU=1.5*Rv*5*T0v,PE=Mv*gv*(h6-L),spring=0.5*kk*(h6-2*L)**2,W=W)
def C_after(Mv,gv,Sv,Rv,T0v,kv):
    L=Rv*T0v/(Mv*gv); P=lambda h: Mv*gv/Sv+kv*(h-2*L)/Sv
    h0=2*L; dh=1e-7*L; dT=(P(h0+dh)*(h0+dh)-P(h0)*h0)*Sv/Rv; dQ=1.5*Rv*dT+quad(lambda h:P(h)*Sv,h0,h0+dh)[0]
    return dQ/dT
r=run(2.0,9.8,0.01,8.31,300.)
assert abs(r['dU']+r['W']-r['Q'])<1e-6 and abs(r['W']-r['PE']-r['spring'])<1e-6*r['W']
for kv in (0.0,1.0,50.0,1e9):
    Cn=C_after(2.0,9.8,0.01,8.31,300.,kv); Mv,gv=2.0,9.8; L=8.31*300/(Mv*gv)
    assert abs(Cn-(1.5*8.31+8.31*Mv*gv/(Mv*gv+2*kv*L)))<1e-4
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{M:2.0,g:9.8,S:0.01,R:8.31,T0:300.,k:37.,L0:8.31*300/(2*9.8)},{M:0.7,g:3.3,S:0.3,R:1.4,T0:2.1,k:2.2,L0:1.4*2.1/(0.7*3.3)}]
f=lambda key:(lambda v: run(v[M],v[g],v[S],v[R],v[T0])[key])
check(__file__,[('1','圧力',M*g/S),('1','L_0',L0v),('2','T_1',f('T1')),('2','Q_1',f('Q1')),('3','高さ',f('h6')),('3','Q',f('Q')),
 ('4','内部エネルギーの増加',f('dU')),('4','ピストンの位置エネルギーの増加',f('PE')),('4','ばねの弾性エネルギー',f('spring')),
 ('5','C',lambda v:C_after(v[M],v[g],v[S],v[R],v[T0],v[k]))],vals=vals,tol=1e-5)
