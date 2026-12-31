# 飛行時間型質量分析：運動を数値積分して到着時刻を出し、差分で 1 次・2 次の係数を求め直す
import sympy as sp
m, q, E, s, D, s0, d = sp.symbols('m q E s D s_0 delta', positive=True)
t = sp.symbols('t', positive=True)
a = q*E/m
t1 = sp.solve(sp.Eq(a*t**2/2, s), t)[0]
T = t1 + D/(a*t1)
dT1 = sp.diff(T, s).subs(s, s0)*d
Dsol = sp.solve(sp.diff(T, s).subs(s, s0), D)[0]
T0 = sp.simplify(T.subs({D: Dsol, s: s0}))
c2 = sp.simplify(sp.diff(T.subs(D, Dsol), s, 2).subs(s, s0)/2)     # 2 次の係数
second = c2*d**2
# (5) 数値で：A と A+1 の到着範囲が重ならない最大の A を探す
import math
def Tn(A, x): return math.sqrt(A)*(math.sqrt(1+x)+1/math.sqrt(1+x))
eps = 0.10
Amax = max(A for A in range(2, 2000) if max(Tn(A, x/100*eps) for x in range(-100, 101)) < Tn(A+1, 0))
print('Dfocus =', Dsol, ' T0 =', T0, ' 2次 =', sp.simplify(second/T0), ' Amax(数値, 1次近似なし) =', Amax)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'T(s)', T), ('2', 'ΔT', dT1), ('3', 'D', Dsol), ('4', 'T_0', T0), ('4', 'T(s_0+δ)-T_0', second)],
      vals=[dict(v, T_0=T0.subs(v)) for v in ({m: 1.3, q: 0.7, E: 2.1, s: 0.8, D: 1.9, s0: 0.6, d: 0.05}, {m: 0.4, q: 1.7, E: 0.9, s: 1.4, D: 0.5, s0: 1.1, d: 0.02})])
