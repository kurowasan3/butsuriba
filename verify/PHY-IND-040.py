# Q171-1 three lamps, coils L and 2L, after opening the switch
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
L,r,E=sp.symbols('L r E',positive=True); I0=E/r
Q1,Q2=sp.symbols('Q1 Q2')
# L1 di1/dt=-r(2i1-i2), L2 di2/dt=r(i1-2i2); L1=L,L2=2L; i1(0)=2I0,i2(0)=I0
s=sp.solve([sp.Eq(-L*2*I0,-r*(2*Q1-Q2)),sp.Eq(-2*L*I0,r*(Q1-2*Q2))],[Q1,Q2]); print(s, 'lamp2:',sp.simplify(s[Q1]-s[Q2]))
print('total heat', sp.Rational(1,2)*L*(2*I0)**2+sp.Rational(1,2)*2*L*I0**2)
# numeric
Lv,rv,Ev=1.0,1.0,1.0; I=Ev/rv
f=lambda t,y:[-rv*(2*y[0]-y[1])/Lv, rv*(y[0]-2*y[1])/(2*Lv)]
t=np.linspace(0,40,400001)
so=solve_ivp(f,[0,40],[2*I,I],t_eval=t,rtol=1e-11,atol=1e-13)
i1,i2=so.y; i_l2=i1-i2
from numpy import trapezoid as tr
print('Q lamp1',tr(i1,t),'Q lamp3',tr(i2,t),'Q lamp2',tr(i_l2,t))
print('heat total',tr(rv*(i1**2+i_l2**2+i2**2),t),'theory',3*Lv*I**2)
k=np.where(np.sign(i_l2[:-1])!=np.sign(i_l2[1:]))[0]; print('lamp2 sign change at t=',t[k][:3])
print('lamp heats', tr(rv*i1**2,t),tr(rv*i_l2**2,t),tr(rv*i2**2,t))
# eigen check
M=sp.Matrix([[-2,1],[sp.Rational(1,2),-1]]); print(M.eigenvals())
# reversal time analytic
lam=sorted([complex(x).real for x in M.eigenvals()]); print(lam)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{L:1.3,r:.7,E:2.9}, {L:.45,r:1.8,E:1.1}]
# S を閉じた定常状態（コイルの電圧 0 で、3個とも電圧 E）のコイルの電流が、開いた直後もそのまま続く
_V=sp.symbols('V_A V_B V_C'); _K1,_K2=sp.symbols('K1 K2')
_s=sp.solve([_V[0]-E,_V[1]-_V[0],_V[2]-_V[1],_K2-_V[2]/r,_K1-_V[1]/r-_K2],[*_V,_K1,_K2],dict=True)[0]
_k1,_k2=_s[_K1],_s[_K2]; _aft=[-_k1,_k1-_k2,_k2]           # 開いた直後の電流（下向きが正）
# 初めの値から減衰する連立微分方程式 di/dt = A i の積分は -A^(-1) i(0)
_A=sp.Matrix([[-2*r/L,r/L],[r/(2*L),-r/L]]); _q=-_A.inv()*sp.Matrix([_k1,_k2])
_H=sp.simplify(L*_k1**2/2+2*L*_k2**2/2)
check(__file__, [('2','消費電力の比 P_1:P_2:P_3',[r*_c**2 for _c in _aft]), ('3','P_2を通過する電気量',sp.simplify(_q[0]-_q[1]))], vals=_vals)
_tex=[('1 P1',_s[_V[0]]/r,E/r), ('1 P2',_s[_V[1]]/r,E/r), ('1 P3',_s[_V[2]]/r,E/r), ('1 K1',_k1,2*E/r), ('1 K2',_k2,E/r),
      ('2 P1',_aft[0],-2*E/r), ('2 P2',_aft[1],E/r), ('2 P3',_aft[2],E/r), ('3 P1',_q[0],2*L*E/r**2), ('3 P3',_q[1],2*L*E/r**2), ('3 H',_H,3*L*E**2/r**2)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
_n={L:Lv,r:rv,E:Ev}
assert _ok(tr(i1,t),_q[0].subs(_n)) and _ok(tr(i2,t),_q[1].subs(_n)) and abs(tr(i_l2,t))<1e-6 and _ok(tr(rv*(i1**2+i_l2**2+i2**2),t),_H.subs(_n))
assert i_l2[0]>0 and i_l2.min()<-1e-3 and _ok(i_l2[0],_aft[1].subs(_n))       # (4) P2 の向きは途中で変わる
