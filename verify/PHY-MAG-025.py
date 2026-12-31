# 180°扇形磁場型の質量分析器：イオンの軌道を数値積分し，到達点・広がり・検出点のずれを小さいパラメータの極限で読み取る
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
q,m,V,B,eps,d0,dl=sp.symbols('q m V B ε δ_0 δ',positive=True)
def fly(qn,mn,Vn,Bn,de):
    v=np.sqrt(2*qn*Vn/mn)                             # 加速：エネルギー保存
    f=lambda t,Y:[Y[2],Y[3],*(qn*np.cross([Y[2],Y[3],0],[0,0,Bn])[:2]/mn)]
    hit=lambda t,Y:Y[1] if t>1e-9 else 1.0; hit.terminal=True; hit.direction=-1
    return solve_ivp(f,[0,10*mn/(qn*Bn)],[0,0,v*np.sin(de),v*np.cos(de)],events=hit,rtol=1e-13,atol=1e-15,dense_output=True)
D=lambda qn,mn,Vn,Bn,de=0.0: fly(qn,mn,Vn,Bn,de).y_events[0][0][0]
def ycross(qn,mn,Vn,Bn,de,xr):                         # x=xr の垂線を（上向きの側で）横切るときの y
    s=fly(qn,mn,Vn,Bn,de); tt=np.linspace(0,s.t_events[0][0],4001); X=s.sol(tt)[0]; i=np.flatnonzero((X[:-1]-xr)*(X[1:]-xr)<0)[0]
    t=brentq(lambda t:s.sol(t)[0]-xr,tt[i],tt[i+1],xtol=1e-15); return s.sol(t)[1]
vals=[{q:1.3,m:0.8,V:2.1,B:0.6,eps:0.01,d0:0.03,dl:0.02},{q:0.5,m:2.4,V:0.7,B:1.7,eps:0.002,d0:0.05,dl:0.04}]
R=[]
for s in vals:
    qn,mn,Vn,Bn=s[q],s[m],s[V],s[B]
    so=fly(qn,mn,Vn,Bn,0.0); v=np.hypot(*so.sol(0)[2:]); D0=so.y_events[0][0][0]
    r=np.max(so.sol(np.linspace(0,so.t_events[0][0],20001))[1])   # 半円の最高点の高さ＝半径
    h=1e-6; dD=(D(qn,mn*(1+h),Vn,Bn)-D0)/h                         # dD/dε
    a=1e-3; w2=(D0-D(qn,mn,Vn,Bn,a))/a**2                          # (D(0)-D(δ))/δ^2 の極限
    # (3) D(δ) は vals の δ で
    Dd=D(qn,mn,Vn,Bn,s[dl])
    # (4) 重ならない ε の境目（数値）と η+δ0^2 を小さい値で比べる
    for eta,dz in [(1e-4,1e-2),(4e-5,2e-3)]:
        top=D(qn,mn,Vn*(1+eta),Bn); f=lambda e: D(qn,mn*(1+e),Vn,Bn,dz)-top
        ec=brentq(f,1e-9,0.1,xtol=1e-16); assert abs(ec/(eta+dz**2)-1)<2e-2, (ec,eta+dz**2)
    # (5) x=r の垂線上のずれ：δ の1次の係数
    b=1e-6; sh=(ycross(qn,mn,Vn,Bn,0.0,r)-ycross(qn,mn,Vn,Bn,b,r))/b
    R.append(dict(v=v,r=r,D=D0,dD=dD,w2=w2,Dd=Dd,sh=sh))
    print({k:round(float(x),7) for k,x in R[-1].items()})
at=lambda k,f=1:(lambda s: R[vals.index(s)][k]*(s[f] if f!=1 else 1))
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1','v',at('v')),('1','r',at('r')),('1','D',at('D')),('2','ΔD',at('dD',eps)),('3','D(δ)',at('Dd')),('3','w',lambda s: R[vals.index(s)]['w2']*s[d0]**2),
                 ('5','ずれ',at('sh',dl))], vals=vals, tol=2e-5)
