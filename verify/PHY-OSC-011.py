# M39-1: Q(2m) held, P(m) hangs by rubber band (k, natural L). Release Q.
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,k,g,L,t=sp.symbols('m k g L t',positive=True)
x0=m*g/k
mu=2*m*m/(3*m); w=sp.sqrt(k/mu)
print('omega^2',sp.simplify(w**2))
# half-band from Q to CM: natural length L/3 -> constant 3k ; Q mass 2m
print('half-band check', sp.simplify(3*k/(2*m)-w**2))
aQ=(2*m*g+k*x0)/(2*m); aP=(m*g-k*x0)/m
print('(1) aQ,aP',sp.simplify(aQ),sp.simplify(aP))
t1=sp.pi/2/w; u=x0*w
print('(2) t1',sp.simplify(t1),' (3) u',sp.simplify(u))
vcm=g*t1
print('(3) vQ',sp.simplify(vcm+u/3),' vP',sp.simplify(vcm-2*u/3))
T=t1+L/u
dQ=g*T**2/2+(L+x0)/3
print('(4) T',sp.simplify(T),' dQ',sp.expand(sp.simplify(dQ)))
vP=g*t - sp.Rational(2,3)*x0*w*sp.sin(w*t)
print('(5) vP(t)=',sp.simplify(vP), ' = g(t-sin(wt)/w)?', sp.simplify(vP-g*(t-sp.sin(w*t)/w)))
print('    vP at T >0 ; g t1-2u/3 =',sp.simplify(g*t1-2*u/3))
# numeric
mm,kk,gg,LL=0.2,40.0,9.8,0.5
def f(tt,y):
    yQ,vQ,yP,vP_=y   # downward coordinates
    s=(yP-yQ)-LL
    T_=kk*s if s>0 else 0.0
    return [vQ,gg+T_/(2*mm),vP_,gg-T_/mm]
ev=lambda tt,y: y[2]-y[0]; ev.terminal=True; ev.direction=-1
x0n=mm*gg/kk
r=solve_ivp(f,[0,5],[0,0,LL+x0n,0],events=ev,rtol=1e-11,atol=1e-13,max_step=1e-4,dense_output=True)
Tn=r.t_events[0][0]; yQ,vQ,yP,vPn=r.y_events[0][0]
sub={m:mm,k:kk,g:gg,L:LL}
print('num T',Tn,' th',float(T.subs(sub)))
print('num Q fall',yQ,' th',float(dQ.subs(sub)))
print('num vQ,vP',vQ,vPn,' th', float((g*T+u/3).subs(sub)), float((g*T-2*u/3).subs(sub)))
ts=np.linspace(0,Tn,4000); vp=r.sol(ts)[3]
print('min vP over motion', vp.min())

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{m:.23,k:37.0,g:9.8,L:.61,t:.05}, {m:1.4,k:52.0,g:9.8,L:1.7,t:.17}]
_e,_a,_b=sp.symbols('_e _a _b',real=True)
_x0=sp.solve(sp.Eq(k*_e,m*g),_e)[0]
_aQ=(2*m*g+k*_e)/(2*m); _aP=(m*g-k*_e)/m                     # 伸び _e のときの運動方程式（下向き正）
_w=sp.sqrt(-sp.diff(_aP-_aQ,_e)); assert sp.simplify((_aP-_aQ).subs(_e,0))==0      # 伸びは 0 を中心に単振動
_s=_x0*sp.cos(_w*t); _t1=sp.pi/2/_w; _q=sp.symbols('_q',positive=True)
_vP=sp.integrate(_aP.subs(_e,_s.subs(t,_q)),(_q,0,t)); _vQ=sp.integrate(_aQ.subs(_e,_s.subs(t,_q)),(_q,0,t))
_vP1,_vQ1=[sp.simplify(_f.subs(t,_t1)) for _f in (_vP,_vQ)]; _u=_vQ1-_vP1
_T=_t1+L/_u                                                  # 自然長のあとは相対速度一定
_H=sp.integrate(_vQ,(t,0,_t1))+_vQ1*(_T-_t1)+g*(_T-_t1)**2/2
check(__file__, [('1','x_0',_x0), ('1','a_Q',_aQ.subs(_e,_x0)), ('1','a_P',_aP.subs(_e,_x0)), ('2','t_1',_t1), ('3','u',_u), ('3','v_Q',_vQ1), ('3','v_P',_vP1),
                 ('4','H',_H), ('5','v_P(t)',_vP)], vals=_vals)
_tex=[('4 T',_T,sp.pi/2*sp.sqrt(2*m/(3*k))+L/g*sp.sqrt(2*k/(3*m)))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _z in _vals: assert _ok(sp.sympify(_f).subs(_z),sp.sympify(_c).subs(_z)), _n
assert _ok(Tn,_T.subs(sub)) and _ok(yQ,_H.subs(sub)) and _ok(vQ,(_vQ1+g*(_T-_t1)).subs(sub)) and _ok(vPn,(_vP1+g*(_T-_t1)).subs(sub))   # 数値積分
assert vp.min()>-1e-9 and _ok(r.sol(float(_t1.subs(sub)))[3],_vP1.subs(sub)) and all(_vP1.subs(_z)>0 for _z in _vals)       # P は上向きに動かない
