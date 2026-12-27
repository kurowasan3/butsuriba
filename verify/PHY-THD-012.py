# P28-1 浮沈子のヒステリシス検証
import sympy as sp
n,R,T,m,rho,g,P,P0,z,H,d=sp.symbols('n R T m rho g P P0 z H delta',positive=True)
V=n*R*T/(P+rho*g*z)
Fup=rho*g*V-m*g
# (1) lid z=0 : leave lid when Fup<0
P1=sp.solve(sp.Eq(Fup.subs(z,0),0),P)[0]; print('P1=',P1)
# (2) equilibrium depth at P0
zc=sp.solve(sp.Eq(Fup.subs(P,P0),0),z)[0]; print('zc=',sp.simplify(zc))
# (3) net downward force at zc+delta (linear)
F=-Fup.subs(P,P0)
k=sp.simplify(sp.diff(F,z).subs(z,zc)); print('dF_down/dz=',k)
# (4) P2 at bottom
P2=sp.solve(sp.Eq(Fup.subs(z,H),0),P)[0]; print('P2=',sp.simplify(P2),' P1-P2=',sp.simplify(P1-P2))
Hmax=sp.solve(sp.Eq(P2,P0/2),H)[0]; print('Hmax=',sp.simplify(Hmax))
# numeric sanity: simulate sinking from lid with P slightly above P1 then reset to P0 at depth z0
import numpy as np
from scipy.integrate import solve_ivp
vals={n:1e-4,R:8.31,T:300,m:2.0e-3,rho:1000,g:9.8,P0:1.0e5}
Pv1=float(P1.subs(vals)); zcv=float(zc.subs(vals)); print('num P1',Pv1,'zc',zcv)
def run(z0,Pval):
    Ff=sp.lambdify((z,),Fup.subs(vals).subs(P,Pval))
    f=lambda t,y:[y[1], -float(Ff(y[0]))/vals[m] - 0.5*y[1]]
    top=lambda t,y:y[0]; top.terminal=True
    bot=lambda t,y:y[0]-10; bot.terminal=True
    s=solve_ivp(f,[0,600],[z0,0],max_step=0.05,events=[top,bot]); return round(s.y[0,-1],3)
print('reset at zc-0.05 ->',run(zcv-0.05,vals[P0]),' reset at zc+0.05 ->',run(zcv+0.05,vals[P0]))
# overdamped motion (inertia negligible): dz/dt = -Fup/gamma, stop at lid/bottom
def run_od(z0,Pval):
    Ff=sp.lambdify((z,),Fup.subs(vals).subs(P,Pval))
    top=lambda t,y:y[0]; top.terminal=True
    bot=lambda t,y:y[0]-10; bot.terminal=True
    s=solve_ivp(lambda t,y:[-float(Ff(y[0]))/0.01],[0,1e4],[z0],events=[top,bot],max_step=1)
    return round(s.y[0,-1],3)
print('overdamped: reset at zc-0.01 ->',run_od(zcv-0.01,vals[P0]),' zc+0.01 ->',run_od(zcv+0.01,vals[P0]))
P2v=float(P2.subs(vals).subs(H,10)); print('P2(H=10)=',P2v,' just below ->',run_od(10-1e-6,P2v-10),' just above ->',run_od(10-1e-6,P2v+10))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{n:1.13e-4,R:8.31,T:296,m:2.1e-3,rho:998,g:9.81,P0:1.013e5,H:4.7,d:.013}, {n:2.3e-4,R:8.31,T:311,m:4.4e-3,rho:1040,g:9.79,P0:9.7e4,H:6.3,d:-.021}]
check(__file__, [('1','P_1',P1), ('4','P_1-P_2',P1-P2)], vals=_vals)
_hm=sp.solve(sp.Eq(Fup.subs({z:H,P:P0/2}),0),H)[0]          # P=P0/2 のとき底でちょうどつり合う H
_tex=[('2 z_c',zc,n*R*T/(m*g)-P0/(rho*g)), ('3 合力',k*d,m**2*g**2/(n*R*T)*d), ('4 P_2',P2,n*R*T*rho/m-rho*g*H), ('4 H の境目',_hm,n*R*T/(m*g)-P0/(2*rho*g))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _s in _vals:
    _f=sp.lambdify((z,P),Fup.subs({a:b for a,b in _s.items() if a not in (H,P0,d)})); _p0=_s[P0]
    _zc,_kd,_p2,_hl=[float(q[2].subs(_s)) for q in _tex]; _p1=float(P1.subs(_s)); assert _p0<_p1 and 0<_zc<_s[H]
    _up=lambda z0,p: bool(np.all(_f(np.linspace(0,z0,200),p)>0))       # ピストンまでずっと上向きの力（慣性は無視）
    _dn=lambda z0,p: bool(np.all(_f(np.linspace(z0,z0+20,200),p)<0))   # 下へずっと下向きの力
    for _q in np.linspace(.01,3*_zc,1501): assert _up(_q,_p0)==(_q<_zc) and _dn(_q,_p0)==(_q>_zc)      # (2) 深さの走査
    for _q in np.linspace(.5*_p1,1.5*_p1,1500): assert _dn(0,_q)==(_q>_p1)                              # (1) P の走査
    for _q in np.linspace(.3*_p2,1.7*_p2,1500): assert _up(_s[H],_q)==(_q<_p2)                          # (4) 底から浮く P
    for _q in np.linspace(.01,3*_hl,1501): assert _up(_q,_p0/2)==(_q<_hl)                               # (4) H の走査
    assert _ok(-_f(_zc+1e-5,_p0)/1e-5,_kd/_s[d],1e-4) and _kd*_s[d]>0                                    # (3) ずれと同じ向き＝不安定
assert run_od(zcv-.01,vals[P0])==0 and run_od(zcv+.01,vals[P0])==10      # 数値積分（(2)）
assert run_od(10-1e-6,P2v-10)==0 and run_od(10-1e-6,P2v+10)==10          # 数値積分（(4)）
