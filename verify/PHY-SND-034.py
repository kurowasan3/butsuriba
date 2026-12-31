# PHY-SND-034 注水と排水：水面の運動方程式 A dh/dt = -a sqrt(2gh) を数値積分し，共鳴振動数を cos(2πf ℓ/V)=0 の最小根から求める
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from anscheck import check

V, L, dl, A, a, g = 340.0, 0.80, 0.025, 2.0e-3, 1.0e-5, 9.8
def fres(h, V=V, L=L, dl=dl):
    ell = L + dl - h
    return brentq(lambda f: np.cos(2 * np.pi * f * ell / V), 1e-6, V / (2 * ell) - 1e-9)
def h_of_f(f):
    return brentq(lambda h: fres(h) - f, 0.0, 0.7)
# (1) 注水の割合
Qs = A * (h_of_f(200.0) - h_of_f(136.0)) / 10.0
# (2) 排水
h0 = h_of_f(200.0)
ev = lambda t, y: y[0] - 0.10; ev.terminal = True
s = solve_ivp(lambda t, y: [-a / A * np.sqrt(2 * g * max(y[0], 0.0))], [0, 200], [h0], events=ev, rtol=1e-11, atol=1e-13)
t10 = s.t_events[0][0]
# (3) 1/f の変化の速さの比（数値微分）
eps = 1e-4
rate_drain = (1 / fres(h0 - a / A * np.sqrt(2 * g * h0) * eps) - 1 / fres(h0)) / eps
rate_fill = (1 / fres(0.3) - 1 / fres(0.3 + Qs / A * eps)) / eps
# (4) 空になるまで
ev0 = lambda t, y: y[0] - 1e-12; ev0.terminal = True
s0 = solve_ivp(lambda t, y: [-a / A * np.sqrt(2 * g * max(y[0], 0.0))], [0, 200], [h0], events=ev0, rtol=1e-11, atol=1e-14, max_step=0.01)
tempty = s0.t_events[0][0]
# 1/f が時間の 1 次関数でないこと（2 階差分が 0 でない）
ts = np.linspace(0, tempty * 0.9, 5)
hs = solve_ivp(lambda t, y: [-a / A * np.sqrt(2 * g * max(y[0], 0.0))], [0, ts[-1]], [h0], t_eval=ts, rtol=1e-11).y[0]
inv = np.array([1 / fres(h) for h in hs]); assert abs(np.diff(inv, 2)).min() > 1e-6
check(__file__, [('1', 'f', lambda s: fres(s['h'], s['V'], s['L'], s['δ'])), ('1', '体積', Qs),
                 ('2', '時間', t10), ('2', '振動数', fres(0.10)), ('3', '倍率', rate_drain / rate_fill),
                 ('4', '時間', tempty), ('4', '振動数', fres(0.0))],
      vals=[{'V': 340.0, 'L': 0.8, 'δ': 0.025, 'h': 0.3}, {'V': 330.0, 'L': 1.1, 'δ': 0.03, 'h': 0.52}], tol=3e-3)
