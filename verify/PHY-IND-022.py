# T20152-1: two rods (m, 2m) on inclined rails in vertical B
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,g,R,B,L,th,t,u=sp.symbols('m g R B L theta t u',positive=True)
c=sp.cos(th); s=sp.sin(th)
# rod1 alone (rod2 fixed): current = B L c v /(2R), force along rail B I L c
U=sp.solve(sp.Eq(m*g*s, B**2*L**2*c**2*u/(2*R)),u)[0]; print('(1) u=',U)
v1,v2=sp.Function('v1')(t),sp.Function('v2')(t)
I=B*L*c*(v1-v2)/(2*R)
eqs=[sp.Eq(m*v1.diff(t), m*g*s - B*I*L*c), sp.Eq(2*m*v2.diff(t), 2*m*g*s + B*I*L*c)]
sol=sp.dsolve(eqs,[v1,v2],ics={v1.subs(t,0):U, v2.subs(t,0):0})
V1=sp.simplify(sol[0].rhs); V2=sp.simplify(sol[1].rhs)
tau=4*m*R/(3*B**2*L**2*c**2)
V1c=U/3+g*s*t+2*U/3*sp.exp(-t/tau); V2c=U/3+g*s*t-U/3*sp.exp(-t/tau)
print('v1 check',sp.simplify(V1-V1c),' v2 check',sp.simplify(V2-V2c))
print('(2) a1(0)',sp.simplify(V1.diff(t).subs(t,0)),' a2(0)',sp.simplify(V2.diff(t).subs(t,0)))
ds=sp.integrate(sp.simplify(V1-V2),(t,0,sp.oo)); print('(5) ds=',sp.simplify(ds), ' expected', sp.simplify(U*tau))
Q=sp.integrate(sp.simplify(I.subs({v1:V1,v2:V2})**2*2*R),(t,0,sp.oo)); print('(6) Q=',sp.simplify(Q),' expected m u^2/3 =',sp.simplify(m*U**2/3))
# energy check: total energy balance
# numeric integration incl. phase before release
vals={m:0.1,g:9.8,R:0.5,B:0.8,L:0.5,th:0.4}
mm,gg,RR,BB,LL,tt=[vals[k] for k in (m,g,R,B,L,th)]
k=BB**2*LL**2*np.cos(tt)**2/(2*RR)
def f(t,y):
    v1,v2,x1,x2=y; F=k*(v1-v2)
    return [gg*np.sin(tt)-F/mm, gg*np.sin(tt)+F/(2*mm), v1, v2]
uu=float(U.subs(vals)); tauv=float(tau.subs(vals))
s=solve_ivp(f,[0,40*tauv],[uu,0,0,0],rtol=1e-11,atol=1e-12)
print('num ds',s.y[2,-1]-s.y[3,-1],' theory',float((U*tau).subs(vals)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_W=sp.simplify(V1-V2); _tau=sp.simplify(-_W/_W.diff(t))      # dw/dt=−w/τ（運動方程式の解から）
assert sp.simplify(_tau.diff(t))==0
_vals=[{m:.13,g:9.8,R:.52,B:.83,L:.47,th:.41,t:.9}, {m:.29,g:9.8,R:1.7,B:1.9,L:.71,th:.83,t:.37}]
for _s in _vals: _s.update({'tau':float(_tau.subs(_s)), u:float(U.subs(_s))})      # 答えは u、τ を使った式
check(__file__, [('1','u',U), ('2','a_1',sp.simplify(V1.diff(t).subs(t,0))), ('2','a_2',V2.diff(t).subs(t,0)), ('3','τ',_tau),
                 ('4','v_1',V1), ('4','v_2',V2), ('5',1,ds), ('6',1,Q)], vals=_vals)
# 記述の欄 (3)
_desc=[('v_1+2v_2 の増える割合',3*g*sp.sin(th),(V1+2*V2).diff(t))]
for _nm,_ans,_got in _desc:
    for _s in _vals: assert _ok(sp.N(sp.sympify(_ans).subs(_s)),sp.N(sp.sympify(_got).subs(_s))), _nm
# 数値積分と比べる（ジュール熱は力学的エネルギーの減少）
_y=s.y[:,-1]; _t=s.t[-1]; _n=dict(vals)
assert _ok(_y[2]-_y[3],ds.subs(_n)) and _ok(_y[0],V1.subs(_n).subs(t,_t)) and _ok(_y[1],V2.subs(_n).subs(t,_t))
_dE=mm*(uu**2-_y[0]**2)/2-mm*_y[1]**2+mm*gg*np.sin(tt)*(_y[2]+2*_y[3]); assert _ok(_dE,Q.subs(_n),1e-5)
