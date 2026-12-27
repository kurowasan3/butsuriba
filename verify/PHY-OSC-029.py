import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
g=r=1.0
# (2) symbolic cos thF = 2/3 cos thV
v0,th,thV=sp.symbols('v0 theta thetaV')
v2=v0**2-2*g*r*(1-sp.cos(th))
F=v2/r+g*sp.cos(th)   # per unit mass, positive outward rail
sol=sp.solve(sp.Eq(F.subs(v0**2,2*g*r*(1-sp.cos(thV))),0),sp.cos(th))
print('cos thF =',sol, ' expected 2/3 cos thV')
# (3) leave at cos thF=-c, pass through centre
def miss(c):
    thF=np.pi-np.arccos(c); v=np.sqrt(g*r*c)
    x0,y0=r*np.sin(thF),-r*np.cos(thF); vx,vy=v*np.cos(thF),v*np.sin(thF)
    t=x0/(-vx)  # time to reach x=0
    return y0+vy*t-0.5*g*t*t
c=brentq(miss,0.1,0.99); print('c=',c,'1/sqrt3=',1/np.sqrt(3))
cosV=-1.5*c; print('thetaV deg',np.degrees(np.arccos(cosV)),' v0^2=',2*g*r*(1-cosV),' 2+sqrt3=',2+np.sqrt(3))
thF=np.pi-np.arccos(c); v=np.sqrt(g*r*c)
x0,y0=r*np.sin(thF),-r*np.cos(thF); vx,vy=v*np.cos(thF),v*np.sin(thF)
hmax=y0+vy**2/(2*g)+r; print('hmax above A',hmax,' 1+4/(3sqrt3)=',1+4/(3*np.sqrt(3)),' h2=',1+np.sqrt(3)/2)
# where it hits circle again
f=lambda t:(x0+vx*t)**2+(y0+vy*t-0.5*g*t*t)**2-r**2
t2=brentq(f,0.5,5); X,Y=x0+vx*t2,y0+vy*t2-0.5*g*t2*t2
print('hit point',X,Y,'angle from bottom (deg, ccw):',np.degrees(np.arctan2(X,-Y))%360)
# numerical check: full motion in outer rail using ODE with constraint until F=0
def rhs(t,s):
    th,om=s; return [om,-g/r*np.sin(th)]
ev=lambda t,s: (r*s[1]**2+g*np.cos(s[0]))  # F/m
ev.terminal=True; ev.direction=-1
s=solve_ivp(rhs,[0,20],[0,np.sqrt(2+np.sqrt(3))],events=ev,rtol=1e-11,atol=1e-12)
print('ODE leave angle',np.degrees(s.y_events[0][0][0]),' expected',np.degrees(thF))
# landing on the floor level (y=-r), left of A
fl=lambda t: y0+vy*t-0.5*g*t*t + r
tl=brentq(fl,0.5,5); print('land x =',x0+vx*tl)
cs=sp.Rational(1,1)/sp.sqrt(3); thFs=sp.pi-sp.acos(cs); vs=sp.sqrt(cs)
T=sp.symbols('T',positive=True)
X0,Y0=sp.sin(thFs),-sp.cos(thFs); VX,VY=vs*sp.cos(thFs),vs*sp.sin(thFs)
sols=sp.solve(sp.Eq(Y0+VY*T-T**2/2,-1),T)
for s_ in sols:
    if s_.is_positive: print('exact land x =',sp.nsimplify(sp.simplify(X0+VX*s_)), sp.N(X0+VX*s_))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_m,_g,_r,_V0,_t,_tV,_f,_c=sp.symbols('m g r v_0 theta theta_V _f _c',positive=True)
_v2=lambda ct,v02: v02-2*_g*_r*(1-ct)                         # エネルギー保存（ct = cosθ）
_F=lambda ct,v02: sp.solve(sp.Eq(_f_-_m*_g*ct,_m*_v2(ct,v02)/_r),_f_)[0]      # 中心向きの運動方程式
_f_,_z=sp.symbols('_f_ _z'); _w2=sp.symbols('_w2')
_V2=lambda ct: sp.solve(sp.Eq(_v2(ct,_w2),0),_w2)[0]          # θ で止まるような v0^2
_cF=sp.solve(sp.Eq(_F(_z,_V2(sp.cos(_tV))),0),_z)[0]
# (3) cosθ1=-_c：離れるとき F=0、速度は接線方向 (-_c, sinθ1)、x=0 で y=0
_s=sp.sqrt(1-_c**2); _u2=sp.solve(sp.Eq(-_m*_g*(-_c),_m*_z/_r),_z)[0]; _u=sp.sqrt(_u2); _T=_r*_s/(_u*_c)
_c1=[_q for _q in sp.solve(sp.simplify((_r*_c+_u*_s*_T-_g*_T**2/2)*_c/_r),_c) if 0<_q<1]; assert len(_c1)==1; _c1=_c1[0]
_w=sp.solve(sp.Eq(_v2(-_c1,_w2),_u2.subs(_c,_c1)),_w2)[0]     # v0^2
_cV=sp.solve(sp.Eq(_v2(_z,_w),0),_z)[0]
_H1=_r+_r*_c1+((_u*_s)**2/(2*_g)).subs(_c,_c1); _H2=_r*(1-_cV)
_vals=[{_m:.6,_g:9.8,_r:.83,_V0:5.1,_t:1.9,_tV:2.2}, {_m:1.7,_g:9.8,_r:1.6,_V0:6.7,_t:.7,_tV:2.9}]
check(__file__, [('1','F',_F(sp.cos(_t),_V0**2)), ('2','cos(θ_F)',_cF), ('3','cos(θ_1)',-_c1), ('3','v_0^2',_w), ('4','θ_V',sp.acos(sp.simplify(_cV))),
                 ('5','H_1',_H1), ('5','H_2',_H2), ('5','H_2-H_1',_H2-_H1), ('5','O での速さ',sp.sqrt(_v2(0,_w)))], vals=_vals)
_tex=[('2 v0^2 の下限',_V2(0),2*_g*_r), ('2 v0^2 の上限',_V2(-1),4*_g*_r),                 # θV が π/2 と π のとき
      ('5 H2-H1 は水平方向の運動エネルギー',_H2-_H1,((_u*_c)**2/(2*_g)).subs(_c,_c1))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
_n={_g:1,_r:1}                                               # 数値（g=r=1）
assert _ok(c,_c1) and _ok(hmax,_H1.subs(_n)) and _ok(np.cos(s.y_events[0][0][0]),-_c1) and _ok(np.hypot(vx,vy-x0/(-vx)),sp.sqrt(_v2(0,_w)).subs(_n))
_e=lambda t,y: y[1]
_e.terminal=True; _e.direction=-1                            # 内側レールがあるとき、止まる角
_so=solve_ivp(rhs,[0,20],[0,float(sp.sqrt(_w.subs(_n)))],events=_e,rtol=1e-11,atol=1e-12); assert _ok(_so.y_events[0][0][0],sp.acos(_cV))
