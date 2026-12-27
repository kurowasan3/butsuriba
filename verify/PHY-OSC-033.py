# J035-1: light ball B (m) hits A (M) on spring; second collision condition
import sympy as sp, numpy as np
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
m,M,v0,k=sp.symbols('m M v0 k',positive=True)
vA,vB=sp.symbols('vA vB')
s=sp.solve([sp.Eq(m*(-v0),m*vB+M*vA), sp.Eq(vB-vA, v0)],[vA,vB])  # B moving left (-v0); elastic: relative velocity reversed
print(s)   # vA negative(left), vB positive(right) for M>m
r=sp.simplify(s[vB]/(-s[vA])); print('r=',r)
x0=brentq(lambda x: np.tan(x)-x, np.pi+1e-6, 1.5*np.pi-1e-6); rc=-np.cos(x0)
print('x0',x0,'rc',rc,'M/m crit',1+2*rc, 'sin x0', np.sin(x0))
# numerical check: simulate positions for several mass ratios; find whether gap closes
def second(Mm,v0=1.0,kk=1.0,m=1.0):
    M=Mm*m; w=np.sqrt(kk/M); vA=-2*m*v0/(m+M); vB=(M-m)*v0/(m+M)
    t=np.linspace(1e-6,40/w,400001); xA=vA/w*np.sin(w*t); xB=vB*t
    gap=xB-xA; i=np.argmax(gap<=0) if np.any(gap<=0) else None
    return None if i is None else (w*t[i], xA[i])
for Mm in [1.0,1.2,1.4,1.43,1.44,1.5,2]:
    print(Mm, second(Mm))
# M=m exact: phase pi, at x=0
print('M=m check:',second(1.0))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_t=sp.symbols('t',positive=True); _w=sp.sqrt(k/M); _r=lambda z,n: float(f'{float(z):.{n}g}')
_f=sp.Function('_f'); _xA=sp.dsolve(sp.Eq(M*_f(_t).diff(_t,2),-k*_f(_t)),ics={_f(0):0,_f(_t).diff(_t).subs(_t,0):s[vA]}).rhs      # A はばねで単振動
_xB=s[vB]*_t
_vals=[{m:.6,M:1.7,k:23,v0:1.9,_t:.41}, {m:1.3,M:1.5,k:54,v0:.7,_t:1.2}]
_e={M:m}; _t2=sp.pi/sp.sqrt(k/m); _xx=sp.simplify(_xA.subs(_e)); assert sp.simplify(_xB.subs(_e))==0      # M=m：B は x=0 に静止
assert sp.simplify(_xx.subs(_t,_t2))==0 and all(_xx.subs(_t,_q*_t2).subs(_vals[0])<0 for _q in np.linspace(.02,.98,40))      # A が次に x=0 に来るのは π/ω
check(__file__, [('1','A',s[vA]), ('1','B',s[vB]), ('2','x_B',_xB), ('3','2回目の衝突の位置 x',sp.simplify(_xx.subs(_t,_t2)))], vals=_vals)
_u=sp.simplify(sp.diff(_xx,_t).subs(_t,_t2)); _s2=sp.solve([sp.Eq(m*_u,m*vA+m*vB),sp.Eq(vB-vA,_u)],[vA,vB])      # 2回目の衝突（B は静止）
_tex=[('2 xA',_xA,-2*m*v0/((M+m)*_w)*sp.sin(_w*_t)), ('3 衝突後の A + v0',_s2[vA]+v0,v0), ('3 衝突後の B',_s2[vB],v0)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
assert _ok(second(1.0)[0],np.pi,1e-4)                        # 数値：M=m の時刻 π/ω（刻み 1e-4）
for _v in _vals: assert all(_xA.subs(_t,_q*sp.pi/_w).subs(_v)<0<_xB.subs(_t,_q*sp.pi/_w).subs(_v) for _q in np.linspace(.02,.98,40)), '4 縮めている間'
# 境界：位置と速度が同時に等しい（θ=ωt、a=v_A/v_B）→ a sinθ=θ、a cosθ=1 → tanθ=θ
_q=sp.symbols('_q',positive=True); _cr=float(sp.solve(sp.Eq((s[vA]/s[vB]).subs(M,_q*m)*np.cos(x0),1),_q)[0])
_lo,_hi=1.3,1.6                                              # 数値：出会うかどうかの境目を二分法で
for _ in range(20):
    _c=(_lo+_hi)/2; _lo,_hi=(_c,_hi) if second(_c) else (_lo,_c)
assert _ok(_lo,_cr,1e-5) and second(1.0)
_xb=_cr_x=float((s[vB]/v0).subs(M,_cr*m).subs(m,1))*x0       # v0/ω を単位にした位置
assert _ok(_xb,float((s[vA]/v0).subs(M,_cr*m).subs(m,1))*np.sin(x0))
for _nm,_c,_f in [('4 M/m',_r(_cr,3),1.43), ('4 1+2|cosθ0|',_cr,1+2*abs(np.cos(x0))), ('4 θ0',_r(x0,3),4.49), ('4 cos',_r(np.cos(x0),3),-.217), ('4 sin',_r(np.sin(x0),3),-.976),
                  ('5 時刻',_r(x0,2),4.5), ('5 位置',_r(_xb,2),.80)]: assert _ok(_c,_f), _nm
