# 熱を通す仕切り：微小変化のエネルギー収支を数値積分して T(V)，仕事 ∫p dV を求める．断熱仕切りの場合は別に計算
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp, quad
n, R, T0, V0, V, al = sp.symbols('n R T_0 V_0 V alpha', positive=True)
def path(a, nv, Rv, T0v, V0v, Vend):
    # d/dV [ (3/2)(1+a) n R T ] = -p,  p = n R T / V ；同時に仕事 W = -∫p dV を積分
    f = lambda Vv, y: [-(nv*Rv*y[0]/Vv)/(1.5*(1+a)*nv*Rv), nv*Rv*y[0]/Vv]
    s = solve_ivp(f, (V0v, Vend), [T0v, 0.0], rtol=1e-11, atol=1e-13)
    return s.y[0, -1], -s.y[1, -1]
def T_of(s):
    a, nv, Rv, T0v, V0v, Vv = (float(s[k]) for k in (al, n, R, T0, V0, V))
    return path(a, nv, Rv, T0v, V0v, Vv)[0]
def p_of(s): return float(s[n])*float(s[R])*T_of(s)/float(s[V])
def W_of(s):
    a, nv, Rv, T0v, V0v = (float(s[k]) for k in (al, n, R, T0, V0))
    return path(a, nv, Rv, T0v, V0v, V0v/8)[1]
vals = [{al: 1.0, n: 1.3, R: 2.1, T0: 1.7, V0: 2.4, V: 0.9}, {al: 1.0, n: 0.6, R: 1.1, T0: 3.2, V0: 1.5, V: 0.2}]
valsg = [{al: 0.7, n: 1.3, R: 2.1, T0: 1.7, V0: 2.4, V: 0.9}, {al: 2.6, n: 0.6, R: 1.1, T0: 3.2, V0: 1.5, V: 0.2}]
# (2) α=1：数値で
nv, Rv, T0v, V0v = 1.0, 1.0, 1.0, 1.0
T2, W1 = path(1.0, nv, Rv, T0v, V0v, V0v/8); Q = 1.5*nv*Rv*(T2 - T0v)
# (3) 断熱仕切り：室Bだけ ∫p dV を数値で
TB = T0v*(8)**(2/3)            # 室Bだけの断熱圧縮（TV^(2/3) 一定）
W2 = quad(lambda Vv: nv*Rv*T0v*V0v**(2/3)/Vv**(5/3), V0v/8, V0v)[0]
Tf = (TB + T0v)/2; pf = nv*Rv*Tf/(V0v/8)
# (4) 極限：大きな α で数値
Wbig = path(1e6, nv, Rv, T0v, V0v, V0v/8)[1]
print(T2, W1, Q, TB, W2, Tf, pf, Wbig, np.log(8))
assert abs(Wbig - np.log(8)) < 1e-4
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
s1 = [{n: 1.0, R: 1.0, T0: 1.0, V0: 1.0, al: 1.0, V: 1.0}]
check(__file__, [('1', 'T', T_of), ('1', 'p', p_of), ('4', 'W', W_of)], vals=valsg, tol=1e-6,
      skip={('2', '温度'): 'α=1 の値の組で下で照合', ('2', 'W_1'): '下で照合', ('2', 'Q'): '下で照合', ('3', 'T_B'): '下で照合', ('3', 'W_2'): '下で照合',
            ('3', '最終の温度'): '下で照合', ('3', '最終の圧力'): '下で照合', ('4', '極限'): '下で照合'})
check(__file__, [('2', '温度', T2), ('2', 'W_1', W1), ('2', 'Q', Q), ('3', 'T_B', TB), ('3', 'W_2', W2), ('3', '最終の温度', Tf), ('3', '最終の圧力', pf), ('4', '極限', Wbig)],
      vals=s1, tol=1e-5, skip={('1', 'T'): '上で照合', ('1', 'p'): '上で照合', ('4', 'W'): '上で照合'})
