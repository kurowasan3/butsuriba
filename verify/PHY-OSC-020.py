# 壁に接した台の溝の小球：厳密な運動方程式（台と小球の2自由度、壁で台が止められる）を小さい θ0 で数値積分して照合
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
M, m, R, g, th0 = sp.symbols('M m R g theta_0', positive=True); tp = sp.Symbol("t'", positive=True)
v0 = R * th0 * sp.sqrt(g / R)                       # 半径 R の振り子、角振幅 θ0
t0 = sp.pi / 2 * sp.sqrt(R / g)
VG = m * v0 / (M + m)
mu = M * m / (M + m)
# 台から見た運動：運動エネルギー (1/2)μ(Rθ')^2、位置エネルギー (1/2) m g R θ^2 （小振動）
w1 = sp.sqrt(m * g * R / (mu * R**2))
T1 = 2 * sp.pi / w1
th1 = v0 / (R * w1)
V = (m * v0 - m * v0 * sp.cos(w1 * tp)) / (M + m)
Vmax = sp.maximum(V, tp, sp.Interval(0, T1))
ell = sp.integrate(V, (tp, 0, T1))

def rhs(Mv, mv, Rv, gv, fixed):
    def f(t, s):
        X, th, Xd, thd = s
        if fixed:
            return [0, thd, 0, -gv / Rv * np.sin(th)]
        A = np.array([[Mv + mv, mv * Rv * np.cos(th)], [mv * Rv * np.cos(th), mv * Rv**2]])
        b = np.array([mv * Rv * thd**2 * np.sin(th), -mv * gv * Rv * np.sin(th)])
        Xdd, thdd = np.linalg.solve(A, b)
        return [Xd, thd, Xdd, thdd]
    return f
Mv, mv, Rv, gv, a0 = 2.0, 0.7, 0.5, 9.8, 2e-3
s = {M: Mv, m: mv, R: Rv, g: gv, th0: a0}
ev = lambda t, y: y[1]; ev.terminal = True; ev.direction = 1
r1 = solve_ivp(rhs(Mv, mv, Rv, gv, True), [0, 5], [0, -a0, 0, 0], events=ev, rtol=1e-12, atol=1e-15)
tt0 = r1.t_events[0][0]; st = r1.y_events[0][0]
assert abs(tt0 / float(t0.subs(s)) - 1) < 1e-4 and abs(st[3] * Rv / float(v0.subs(s)) - 1) < 1e-4
Tn = float(T1.subs(s))
ts = np.linspace(0, 3 * Tn, 3001)
r2 = solve_ivp(rhs(Mv, mv, Rv, gv, False), [0, 3 * Tn], st, t_eval=ts, rtol=1e-12, atol=1e-15)
Xd = r2.y[2]
assert Xd.min() > -1e-9                                   # 台は左へ動かない
assert abs(Xd.max() / float(Vmax.subs(s)) - 1) < 1e-3
assert abs(np.abs(r2.y[1]).max() / float(th1.subs(s)) - 1) < 1e-3
iT = np.argmin(abs(ts - Tn)); assert abs(r2.y[0][iT] / float(ell.subs(s)) - 1) < 1e-3
assert abs(Xd[1500] / float(V.subs({**s, tp: ts[1500]})) - 1) < 1e-3

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{M: 2.0, m: 0.7, R: 0.5, g: 9.8, th0: 0.05, tp: 0.37}, {M: 0.6, m: 1.4, R: 1.2, g: 9.8, th0: 0.08, tp: 1.9}]
check(__file__, [('1', 't_0', t0), ('1', 'v_0', v0), ('2', 'V_G', VG), ('2', 'T_1', T1), ('3', 'θ_1', th1),
                 ('4', 'V', V), ('4', 'V_max', Vmax), ('4', 'ℓ', ell)], vals=vals)
