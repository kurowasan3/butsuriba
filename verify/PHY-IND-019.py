# T20092-1 verification: coil through two adjacent opposite-field strips
import numpy as np
from scipy.integrate import solve_ivp
m,R,B,b,a,g=0.05,0.1,2.0,0.2,0.02,9.8
K=B**2*b**2/R
v0=m*g/K; h=v0**2/(2*g)
def fac(x):  # x: displacement of lower side below P
    if 0<=x<a: return 1
    if a<=x<2*a: return 4
    if 2*a<=x<3*a: return 1
    return 0
def rhs(t,y):
    x,v=y; return [v, g-fac(x)*K*v/m]
def ev(X):
    f=lambda t,y: y[0]-X; f.terminal=True; f.direction=1; return f
# start at P with speed v0 (released from height h)
# check free fall from h gives v0
print('v0',v0,'sqrt(2gh)',np.sqrt(2*g*h))
res={}
y=[0,v0]; t=0; heat=0
for X in [a,2*a,3*a]:
    s=solve_ivp(rhs,[t,t+50],y,events=ev(X),max_step=1e-4,rtol=1e-10,atol=1e-12,dense_output=True)
    tt=s.t_events[0][0]; yy=s.y_events[0][0]
    # heat = integral of fac*K*v^2
    ts=np.linspace(t,tt,20001); vs=s.sol(ts)[1]; xs=s.sol(ts)[0]
    fs=np.array([fac(xx-1e-12) if xx>=X-1e-9 else fac(xx) for xx in xs])
    q=np.trapezoid(fs*K*vs**2,ts)
    res[X]=(tt-t,yy[1],q); t=tt; y=list(yy)
t1,vA,q1=res[a]; t2,u,q2=res[2*a]; t3,w,q3=res[3*a]
print('phase1 time',t1,'a/v0',a/v0,'v end',vA)
print('u',u,'> v0/4',v0/4)
print('t2',t2,'formula',4*a/v0-(v0-u)/g)
print('Q2',q2,'formula',m*g*a+0.5*m*(v0**2-u**2))
print('t3',t3,'formula',a/v0+(w-u)/g, 'w<v0',w,v0)
print('total',t1+t2+t3,'formula',6*a/v0+(w-v0)/g)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*(abs(float(b)) or 1)
import sympy as sp
_m,_g,_R,_B,_b,_a,_v,_v0,_u,_w,_h,_t=sp.symbols('m g R B b a v v_0 u w h t',positive=True)
# 下の辺・上の辺がある場所の磁場の向き（裏→表 +1、表→裏 -1、なし 0）
_sec=[(1,0),(-1,1),(0,-1)]
_e=[abs(lo-up)*_B*_b*_v for lo,up in _sec]                 # 回路1周の起電力
_F=[abs(lo-up)*_B*_b*q/_R for (lo,up),q in zip(_sec,_e)]   # 2つの辺が受ける力の和
_vt=[sp.solve(sp.Eq(f,_m*_g),_v)[0] for f in _F]           # 各区間で重力とつり合う速さ
_hh=sp.solve(sp.Eq(_m*_g*_h,_m*_vt[0]**2/2),_h)[0]
_R0=sp.solve(sp.Eq(_vt[0],_v0),_R)[0]                      # v0 を使って R を消す
_imp=[(f/_v*_a).subs(_R,_R0) for f in _F]                  # 磁場の力の力積 ∫F dt = (F/v)×a
_tm=lambda js,v1,v2: sp.solve(sp.Eq(_m*_g*_t-sum(js),_m*(v2-v1)),_t)[0]
_T=_tm(_imp,_v0,_w); _t2=_tm(_imp[1:2],_v0,_u); _Q2=sp.solve(sp.Eq(_m*_g*_a-_h,_m*(_u**2-_v0**2)/2),_h)[0]
_vals=[{_m:.053,_g:9.8,_R:.13,_B:1.9,_b:.23,_a:.027,_v:.61,_v0:.37,_u:.14,_w:.29}, {_m:1.7,_g:9.8,_R:2.4,_B:.72,_b:1.3,_a:.55,_v:2.8,_v0:4.6,_u:3.1,_w:3.9}]
check(__file__, [(1,f'区間{i+1}の起電力',_e[i]) for i in range(3)]+[(1,f'区間{i+1}の力',_F[i]) for i in range(3)]
      +[('2','h',_hh), ('3','uはv_0の何倍より大きいか',sp.simplify(_vt[1]/_vt[0])), ('4','T',_T)], vals=_vals)
# (3) 文中の式
_an=lambda m,g,a,v0,u: (m*g*a+m*(v0**2-u**2)/2,4*a/v0-(v0-u)/g)
for _n in _vals:
    _A=_an(*[_n[q] for q in (_m,_g,_a,_v0,_u)]); assert _ok(_Q2.subs(_n),_A[0]) and _ok(_t2.subs(_n),_A[1])
# 数値積分
_A=_an(m,g,a,v0,u); assert _ok(q2,_A[0]) and _ok(t2,_A[1]) and _ok(vA,v0) and v0/4<u<v0
assert _ok(t1+t2+t3,_T.subs({_a:a,_g:g,_v0:v0,_w:w}))
