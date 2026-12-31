# 室温の応答：熱収支の微分方程式を数値積分し，定常になった後の振幅比・遅れ・平均を波形から読み取って比べる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def run(C, G, P, T0, A, w):
    f = lambda t, y: [(P - G * (y[0] - (T0 + A * np.sin(w * t)))) / C]
    Tp = 2 * np.pi / w
    t = np.linspace(30 * Tp, 31 * Tp, 20001)
    so = solve_ivp(f, [0, 31 * Tp], [T0], t_eval=t, rtol=1e-10, atol=1e-12, max_step=Tp / 200)
    y = so.y[0]; Tm = y.mean(); B = (y.max() - y.min()) / 2
    lag = (t[np.argmax(y)] - (30 * Tp + Tp / 4)) % Tp
    # 室温の最高の瞬間の外気温
    tmx = t[np.argmax(y)]; Tout = T0 + A * np.sin(w * tmx)
    return Tm, B, lag, Tout, y.max()
w = 2 * np.pi / 24.0
for C, G, P in [(3.0, 1.0, 0.0), (5.0, 2.0, 1.5), (100.0, 1.0, 0.0)]:
    Tm, B, lag, Tout, Tmax = run(C, G, P, 10.0, 4.0, w)
    assert abs(Tm - (10 + P / G)) < 1e-3 and abs(B - 4 / np.sqrt(1 + (w * C / G) ** 2)) < 1e-3
    assert abs(w * lag - np.arctan(w * C / G)) < 2e-3 and lag < 6.0
    if P == 0: assert abs(Tout - Tmax) < 1e-3
# (3) 遅れ 4.0 h から τ を探す
from scipy.optimize import brentq
tau = brentq(lambda tau: run(tau, 1.0, 0, 0, 1.0, w)[2] - 4.0, 1, 20)
Bratio = run(tau, 1.0, 0, 0, 1.0, w)[1]
B4 = run(tau, 2.0, 0, 0, 1.0, w)[1]; lag4 = run(tau, 2.0, 0, 0, 1.0, w)[2]
print('tau', tau, 'B/A', Bratio, ' G2倍: B/A', B4, 'lag', lag4)
assert lag4 < 4.0
T0s, Ps, Gs, Cs, ws, As = sp.symbols('T_0 P G C ω A')
check(__file__, [('1', 'T_m', T0s + Ps / Gs), ('2', 'tanφ', ws * Cs / Gs), ('2', 'B', As / sp.sqrt(1 + (ws * Cs / Gs) ** 2)),
                 ('3', 'B/A', Bratio), ('3', 'τ', float(f'{tau:.2g}')), ('4', 'B/A', float(f'{B4:.2g}'))],
      vals=[{'T_0': 10, 'P': 2, 'G': 0.5, 'C': 3, 'ω': 0.26, 'A': 4}, {'T_0': 280, 'P': 50, 'G': 7, 'C': 1, 'ω': 2, 'A': 0.3}], tol=1e-4)
