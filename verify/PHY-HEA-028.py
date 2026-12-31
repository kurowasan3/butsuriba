# 熱容量の測定：微分方程式をそのまま数値積分して，定常温度・切った直後の傾き・冷却時間・終盤の時定数を求める
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

G, th0 = 0.50, 20.0
C0_true, a_true = 180.0, 1 / 180
C = lambda th: C0_true * (1 + a_true * (th - th0))
def heat_then_off(P):
    so = solve_ivp(lambda t, y: [(P - G * (y[0] - th0)) / C(y[0])], [0, 2e4], [th0], rtol=1e-12, atol=1e-12)
    ths = so.y[0][-1]
    return ths, G * (ths - th0) / C(ths)        # 切った直後の下がる速さ
s1, r1 = heat_then_off(10); s2, r2 = heat_then_off(30)
print('定常', s1, s2, ' 傾き', r1, r2)
# 測定値から逆に C0, α を（連立方程式）
c0, al = sp.symbols('c0 al')
sol = sp.solve([sp.Eq(c0 * (1 + al * (s1 - th0)), 10 / r1), sp.Eq(c0 * (1 + al * (s2 - th0)), 30 / r2)], [c0, al], dict=True)[0]
C0, alpha = float(sol[c0]), float(sol[al]); print('C0', C0, 'α', alpha)
ev = lambda t, y: y[0] - 40; ev.terminal = True
so = solve_ivp(lambda t, y: [-G * (y[0] - th0) / C(y[0])], [0, 1e5], [80.0], events=ev, rtol=1e-12, atol=1e-12)
t3 = so.t_events[0][0]; print('t', t3)
# 終盤：u が 1/e になる時間（u=1e-3 → e^-1 倍）
ev2 = lambda t, y: y[0] - th0 - 1e-3 / np.e; ev2.terminal = True
so2 = solve_ivp(lambda t, y: [-G * (y[0] - th0) / C(y[0])], [0, 1e5], [th0 + 1e-3], events=ev2, rtol=1e-12, atol=1e-15)
tau = so2.t_events[0][0]; print('τ', tau)
so3 = solve_ivp(lambda t, y: [-G * (y[0] - th0) / C(80)], [0, 1e5], [80.0], events=ev, rtol=1e-12, atol=1e-12)
t5 = so3.t_events[0][0]; print("t'", t5)
assert t3 < t5
P_, G_, th, th0_, C0_, a_ = sp.symbols('P G θ θ_0 C_0 α')
check(__file__, [('1', 'dθ/dt', (P_ - G_ * (th - th0_)) / (C0_ * (1 + a_ * (th - th0_)))), ('1', 'θ_s', th0_ + P_ / G_),
                 ('2', 'C_0', C0), ('2', 'α', float(f'{alpha:.2g}')), ('3', 't', float(f'{t3:.2g}')), ('4', 'τ', float(f'{tau:.2g}')), ('5', "t'", float(f'{t5:.2g}'))],
      vals=[{'P': 10, 'G': 0.5, 'θ': 33, 'θ_0': 20, 'C_0': 180, 'α': 0.0056}, {'P': 3, 'G': 2, 'θ': 5, 'θ_0': -7, 'C_0': 40, 'α': 0.02}], tol=1e-6)
