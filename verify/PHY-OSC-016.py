# 断面積 S と 2S の U 字管：液体の各部分の重心・速さから直接エネルギーを作り、ラグランジュ形式（SymPy）で周期を出して照合
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
rho, S, g, l, x, v, a = sp.symbols('rho S g l x v a', positive=True)
q, qd = sp.symbols('q qd')
# 液面：左 l+q、右 l-q/2（連結部からの高さ）。位置エネルギーは各液柱の重心で
U_full = rho * S * (l + q) * g * (l + q) / 2 + rho * 2 * S * (l - q / 2) * g * (l - q / 2) / 2
U = sp.expand(U_full - U_full.subs(q, 0))
K_full = sp.Rational(1, 2) * rho * S * (l + q) * qd**2 + sp.Rational(1, 2) * rho * 2 * S * (l - q / 2) * (qd / 2)**2
K0 = K_full.subs(q, 0)                                  # 微小振動
w2 = sp.simplify(sp.diff(U, q, 2).subs(q, 0) / sp.diff(K0, qd, 2))
T = 2 * sp.pi / sp.sqrt(w2)
V = a * sp.sqrt(w2) / 2
# 一様な管（全長 3l）
Tp = 2 * sp.pi * sp.sqrt(3 * rho * S * l / (2 * rho * g * S))
# 数値：非線形のまま（K, U をそのまま）小振幅で積分し、周期を測る
lv, gv, Sv, rv, av = 0.3, 9.8, 1.0, 1.0, 1e-4
Kf = sp.lambdify((q, qd), K_full.subs({rho: rv, S: Sv, l: lv}))
Mq = sp.lambdify(q, sp.diff(K_full, qd, 2).subs({rho: rv, S: Sv, l: lv}))
dMq = sp.lambdify(q, sp.diff(sp.diff(K_full, qd, 2), q).subs({rho: rv, S: Sv, l: lv}))
dU = sp.lambdify(q, sp.diff(U_full, q).subs({rho: rv, S: Sv, l: lv, g: gv}))
f = lambda t, y: [y[1], (-dU(y[0]) - 0.5 * dMq(y[0]) * y[1]**2) / Mq(y[0])]
ev = lambda t, y: y[1]; ev.direction = 1
r = solve_ivp(f, [0, 5], [-av, 0], events=ev, rtol=1e-12, atol=1e-15, max_step=1e-3)
Tn = r.t_events[0][1] - r.t_events[0][0]
assert abs(Tn / float(T.subs({l: lv, g: gv})) - 1) < 1e-4
vmax_right = max(abs(np.array(r.y[1]))) / 2
assert abs(vmax_right / float(V.subs({a: av, l: lv, g: gv})) - 1) < 1e-3

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{rho: 1000, S: 2e-4, g: 9.8, l: 0.3, x: 0.02, v: 0.4, a: 0.03}, {rho: 13600, S: 5e-5, g: 9.8, l: 0.17, x: 0.011, v: 0.13, a: 0.01}]
check(__file__, [('1', '右の管の液面が下がる距離', x / 2), ('1', '高さの差', x + x / 2), ('2', 'U', U.subs(q, x)),
                 ('3', 'K', K0.subs(qd, v)), ('4', 'T', T), ('5', 'V', V), ('6', "T/T'", T / Tp)], vals=vals)
