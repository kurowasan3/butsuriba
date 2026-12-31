# 壁までの最速の直線レール：レールに沿った運動を数値積分し，最小化と等時性を数値で確かめる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar
L,g,th,D=sp.symbols('L g θ D',positive=True)
def time_to(gn,dx,dy):                                  # A=(0,0) から (dx,-dy) まで直線レールをすべる時間（法線力は加速度に入れず，重力の接線成分だけで積分）
    ell=np.hypot(dx,dy); acc=gn*dy/ell
    ev=lambda t,Y:Y[0]-ell; ev.terminal=True
    s=solve_ivp(lambda t,Y:[Y[1],acc],[0,1e3],[0,0],events=ev,rtol=1e-12,atol=1e-14); return s.t_events[0][0]
vals=[{L:2.45,g:9.8,th:0.4,D:1.3},{L:0.8,g:9.8,th:1.1,D:0.35}]
R=[]
for s in vals:
    t1=time_to(s[g],s[L],s[L]*np.tan(s[th]))
    v1=s[g]*np.sin(s[th])*t1                              # 等加速度で t1 後の速さ
    r=minimize_scalar(lambda a: time_to(s[g],s[L],s[L]*np.tan(a)),bounds=(0.05,1.5),method='bounded',options={'xatol':1e-10})
    # 等時性：直径 D の円の最上点から，いろいろな点への時間
    ts=[time_to(s[g],s[D]/2*np.sin(p),s[D]/2*(1-np.cos(p))) for p in np.linspace(0.3,3.0,7)]
    assert np.ptp(ts)<1e-9*ts[0]
    # 壁に接する等時円の直径：最速の到達点 (L, L tanθ*) を通り最上点が A の円
    yb=s[L]*np.tan(r.x); Dc=(s[L]**2+yb**2)/yb
    R.append(dict(v1=v1,t1=t1,deg=np.degrees(r.x),tmin=r.fun,tc=ts[0],Dc=Dc))
    print({k:round(float(x),8) for k,x in R[-1].items()})
assert abs(R[0]['tmin']-1.0)<1e-6
at=lambda k:(lambda s: R[vals.index(s)][k])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1','v',at('v1')),('1','t',at('t1')),('2','θ',R[0]['deg']),('2','t_min',R[0]['tmin']),('3','t',at('tc')),('4','D',at('Dc'))], vals=vals, tol=2e-6)
