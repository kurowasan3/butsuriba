# 磁場（-z）と電場（-y）がある y>0 の領域に入る荷電粒子：運動方程式を数値積分して読み取る
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
m,q,E,B,u,y=sp.symbols('m q E B u y',positive=True)
def run(mn,qn,En,Bn,un):
    def f(t,Y):
        F=qn*np.cross([Y[2],Y[3],0],[0,0,-Bn])+np.array([0,-qn*En,0]); return [Y[2],Y[3],F[0]/mn,F[1]/mn]
    top=lambda t,Y:Y[3]; top.direction=-1
    back=lambda t,Y:Y[1] if t>1e-9 else 1.0; back.terminal=True; back.direction=-1
    return solve_ivp(f,[0,1e4*mn/(qn*Bn)],[0,0,0,un],events=[top,back],rtol=1e-12,atol=1e-14,dense_output=True)
def ymax(mn,qn,En,Bn,un):
    s=run(mn,qn,En,Bn,un); return s.sol(s.t_events[0][0])[1]
vals=[{m:0.9,q:1.3,E:1.1,B:0.7,u:2.3,y:0.4},{m:2.2,q:0.6,E:0.3,B:1.9,u:0.8,y:0.2}]
R=[]
for s in vals:
    mn,qn,En,Bn,un=s[m],s[q],s[E],s[B],s[u]; so=run(mn,qn,En,Bn,un)
    tt=so.t_events[0][0]; yt=so.sol(tt)[1]; assert s[y]<yt
    t1=brentq(lambda t: so.sol(t)[1]-s[y],0,tt,xtol=1e-15); Y=so.sol(t1)
    # E=3Bu/4 の場合
    E34=0.75*Bn*un; s2=run(mn,qn,E34,Bn,un); t2=s2.t_events[0][0]; Y2=s2.sol(t2)
    F=qn*np.cross([Y2[2],Y2[3],0],[0,0,-Bn])+np.array([0,-qn*E34,0]); vv=np.hypot(Y2[2],Y2[3])
    rho=vv**2/(abs(Y2[2]*F[1]-Y2[3]*F[0])/vv/mn)    # ρ = v^2 / a_⊥
    Ye=s2.y_events[1][0]; assert abs(Ye[2])<1e-7*un and Ye[3]<0
    R.append(dict(v=np.hypot(Y[2],Y[3]),vx=Y[2],ym=yt,ym34=Y2[1],sp=vv,rho=rho,ve=np.hypot(Ye[2],Ye[3]),
                  lim0=ymax(mn,qn,1e-7*Bn*un,Bn,un),limE=ymax(mn,qn,1e4*Bn*un,Bn,un)*1e4*Bn*un/En))
    print({k:round(float(v),8) for k,v in R[-1].items()})
at=lambda k:(lambda s: R[vals.index(s)][k])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1','v',at('v')),('2','v_x',at('vx')),('3','y_max',at('ym')),('3','y_max（E=3Bu/4）',at('ym34')),('4','速さ',at('sp')),('4','ρ',at('rho')),
                 ('4','x軸に達したときの速さ',at('ve')),('5','E→0の極限',at('lim0')),('5','近似のy_max',at('limE'))], vals=vals, tol=2e-6)
