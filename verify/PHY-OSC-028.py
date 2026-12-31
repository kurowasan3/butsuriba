# 回転する放物線の針金：床から見た3次元の運動を、拘束（z = r^2/(2a)、方位角 = Ωt）つきの厳密な運動方程式で積分して照合
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m, g, a, r, Om, r0 = sp.symbols('m g a r Omega r_0', positive=True)
O0 = sp.sqrt(g / a)
# (1) 接線方向の成分：ベクトルで直接計算
tang = sp.Matrix([1, r / a]) / sp.sqrt(1 + r**2 / a**2)
F = (sp.Matrix([m * Om**2 * r, -m * g]).T * tang)[0]
assert sp.simplify(F.subs(Om, O0)) == 0
# (2) 有効ポテンシャルの2階微分と有効質量
q, qd = sp.symbols('q qd')
Lag = sp.Rational(1, 2) * m * (qd**2 * (1 + q**2 / a**2) + Om**2 * q**2) - m * g * q**2 / (2 * a)
w2 = sp.simplify(-sp.diff(Lag, q, 2).subs({q: 0, qd: 0}) / sp.diff(Lag, qd, 2).subs(q, 0))
T = 2 * sp.pi / sp.sqrt(w2)
O1 = O0 / 2
w1 = sp.sqrt(w2.subs(Om, O1))
t1 = sp.pi / 2 / w1; v1 = r0 * w1
E0 = sp.Rational(1, 2) * m * (O1 * r0)**2 + m * g * r0**2 / (2 * a)
E1 = sp.Rational(1, 2) * m * v1**2
dE = sp.simplify(E0 - E1)

# 数値：厳密なラグランジアン（Ω1 一定）で積分
av, gv, mv = 0.5, 9.8, 1.0; r0v = 0.005
o1 = float(O1.subs({g: gv, a: av}))
def f(t, y):
    rr, rd = y
    # d/dt[(1+r^2/a^2) r'] - (r/a^2) r'^2 - Ω^2 r + g r/a = 0
    rdd = ((o1**2 - gv / av) * rr - rr * rd**2 / av**2) / (1 + rr**2 / av**2)
    return [rd, rdd]
ev = lambda t, y: y[0]; ev.terminal = True; ev.direction = -1
sol = solve_ivp(f, [0, 10], [r0v, 0], events=ev, rtol=1e-12, atol=1e-16)
tn = sol.t_events[0][0]; vn = abs(sol.y_events[0][0][1])
sv = {g: gv, a: av, r0: r0v, m: mv}
assert abs(tn / float(t1.subs(sv)) - 1) < 1e-4 and abs(vn / float(v1.subs(sv)) - 1) < 1e-4
# 床から見たエネルギー（鉛直方向の運動エネルギーも含めて厳密に）
En = lambda rr, rd: 0.5 * mv * (rd**2 * (1 + rr**2 / av**2) + (o1 * rr)**2) + mv * gv * rr**2 / (2 * av)
dn = En(r0v, 0) - En(0, sol.y_events[0][0][1])
assert abs(dn / float(dE.subs(sv)) - 1) < 1e-4
# Ω<Ω0 の周期
ov = 0.6 * float(O0.subs({g: gv, a: av}))
f2 = lambda t, y: [y[1], ((ov**2 - gv / av) * y[0] - y[0] * y[1]**2 / av**2) / (1 + y[0]**2 / av**2)]
ev2 = lambda t, y: y[1]; ev2.direction = 1
s2 = solve_ivp(f2, [0, 10], [1e-4, 0], events=ev2, rtol=1e-12, atol=1e-16)
assert abs(np.diff(s2.t_events[0])[0] / float(T.subs({g: gv, a: av, Om: ov})) - 1) < 1e-5

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{m: 0.2, g: 9.8, a: 0.4, r: 0.13, Om: 2.1, r0: 0.01}, {m: 1.7, g: 9.8, a: 1.3, r: 0.9, Om: 0.8, r0: 0.04}]
check(__file__, [('1', 'F', F), ('2', 'T', T), ('3', 't_1', t1), ('3', 'v_1', v1), ('4', '減少量', dE)], vals=vals)
