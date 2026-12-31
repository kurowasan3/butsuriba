# PHY-OPT-115 逃げ水：光線の方程式 h'' = (1+h'^2) n'(h)/n(h) を数値積分し（放物線の近似を使わずに），射撃法で各量を求める
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from anscheck import check
def ray(h0, s0, x_end, g, events=None):
    f = lambda x, y: [y[1], (1 + y[1]**2) * g / (1 + g * y[0])]
    return solve_ivp(f, [0, x_end], [h0, s0], rtol=1e-11, atol=1e-13, events=events, dense_output=True)
def D_of(g, H):    # 地面すれすれ（水平）に出た光線が高さ H に達する水平距離
    ev = lambda x, y: y[0] - H; ev.terminal = True
    return ray(0.0, 0.0, 1e5, g, ev).t_events[0][0]
def psic_of(g, H):
    D = D_of(g, H); sol = ray(0.0, 0.0, D, g); return sol.y[1][-1]       # 目での傾き＝見下ろす角
g_, H_ = 4.0e-4, 2.0
D_ = D_of(g_, H_); ps = psic_of(g_, H_)
# (1) 光線に沿って α^2 と 2γ(h-h_m) を比べる（h_m=0.3 の光線）
sol = ray(0.3, 0.0, 120, g_); h, s = sol.y
a = np.arctan(s)
assert np.max(np.abs(a**2 - 2 * g_ * (h - 0.3))) < 2e-3 * np.max(a**2)
# (4) 柱：目から傾き -ψ で出した光線（逆向き）が X で高さ y に達するように射撃
X_ = 150.0
def hit(sl): return ray(H_, sl, X_, g_).y[0][-1]
def shoot(y): return brentq(lambda sl: hit(sl) - y, -0.2, 0.2)
def minh(sl):
    sol = ray(H_, sl, X_, g_); return sol.y[0].min()
# 見える限界：光線の最低点がちょうど地面
sl_c = brentq(lambda sl: minh(sl) + 0 - 0.0, -ps * 1.5, -ps * 0.5)
yc = hit(sl_c)
top = shoot(3.0); shift = np.arctan((3.0 - H_) / X_) - np.arctan(top)
# 地面より下を通る光線は見えないことの確認
assert minh(shoot(yc * 0.9)) < 0 and minh(shoot(yc * 1.1)) > 0
D05 = D_of(g_, 0.5)
gm, H, h, hm = sp.symbols('gamma H h h_m', positive=True)
sets = [{gm: 4e-4, H: 2.0, h: 1.0, hm: 0.3}, {gm: 1e-3, H: 1.5, h: 2.5, hm: 0.8}]
def a2(v):   # h_m の高さで水平な光線が高さ h に達したときの α^2
    ev = lambda x, y: y[0] - v[h]; ev.terminal = True
    sol = ray(v[hm], 0.0, 1e5, v[gm], ev); return np.arctan(sol.y[1][-1])**2
check(__file__, [('1', 'α²', a2), ('2', 'D', lambda v: D_of(v[gm], v[H])), ('2', '値', D_),
                 ('3', 'ψ_c', lambda v: psic_of(v[gm], v[H])), ('3', '距離', H_ / ps),
                 ('4', 'y_c', yc), ('4', 'ずれ', shift), ('5', 'D', D05)],
      vals=sets, tol=5e-3)
