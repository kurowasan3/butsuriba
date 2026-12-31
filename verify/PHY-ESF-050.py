# 線電荷と針金のビーズ：電場の成分をベクトルで作って運動を数値積分し、周期・速さ・最大の力・O までの時間を求め直す
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar
q, lam, e0, m, h, x = sp.symbols('q lambda epsilon_0 m h x', positive=True)
X = sp.symbols('X', real=True)
r_vec = sp.Matrix([X, h])                       # 線電荷 L から見たビーズの位置（L は (0,-h)）
Evec = lam/(2*sp.pi*e0)*r_vec/(r_vec.dot(r_vec))
Fx = sp.simplify(-q*Evec[0])
K = sp.diff(-Fx, X).subs(X, 0)
T0 = 2*sp.pi*sp.sqrt(m/K)
vals = {q: 1.1, lam: 0.8, e0: 0.3, m: 0.7, h: 0.9}
f = sp.lambdify(X, Fx.subs(vals))
H = vals[h]
ev = lambda t, y: y[0]; ev.terminal = True
s = solve_ivp(lambda t, y: [y[1], f(y[0])/vals[m]], [0, 100], [np.sqrt(3)*H, 0], events=ev, rtol=1e-11, atol=1e-12)
vO, tq = abs(s.y_events[0][0][1]), s.t_events[0][0]
opt = minimize_scalar(lambda xx: -abs(f(xx)), bounds=(1e-6, 10*H), method='bounded', options={'xatol': 1e-10})
T0n = float(T0.subs(vals))
print('Fx =', Fx, ' T0 =', T0, ' vO =', vO, ' xmax =', opt.x, ' Fmax =', -opt.fun, ' O までの時間/(T0/4) =', tq/(T0n/4))
assert tq > T0n/4
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'F_x', Fx.subs(X, x)), ('2', 'T_0', T0), ('3', 'v', lambda _: vO), ('4', 'x', lambda _: opt.x), ('4', '最大値', lambda _: -opt.fun)],
      vals={**vals, x: 1.7}, tol=1e-5)
