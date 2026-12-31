# チャージポンプ：抵抗をはさんだ回路の過渡を数値積分して，くみ上げをくり返し，電圧・熱・負荷のある定常状態を直接求める
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def pump(E, C, k, cycles, Ra=0.7, Rb=1.3, load=0.0):
    qC, qK, heat, W = 0.0, 0.0, 0.0, 0.0     # qC：極板 X の電気量，qK：極板 Z の電気量
    hist = []
    for n in range(cycles):
        # 状態 a：X は正極，Y は負極（抵抗 Ra を通る）
        f = lambda t, y: [(E - y[0]/C)/Ra, ((E - y[0]/C)/Ra)**2*Ra, E*(E - y[0]/C)/Ra]
        y = solve_ivp(f, (0, 40*Ra*C), [qC, 0, 0], rtol=1e-11, atol=1e-14).y[:, -1]
        qC = y[0]; heat += y[1]; W += y[2]
        if n == 0: X_after_a = qC
        # 状態 b：Y は正極（電位 E），X と Z が抵抗 Rb でつながる
        def g(t, y):
            i = (E + y[0]/C - y[1]/(k*C))/Rb
            return [-i, i, i*i*Rb, E*i]          # 電池は Y に i を送り出す
        y = solve_ivp(g, (0, 40*Rb*C*k/(k + 1)), [qC, qK, 0, 0], rtol=1e-11, atol=1e-14).y[:, -1]
        qC, qK = y[0], y[1]; heat += y[2]; W += y[3]
        hist.append((qK/(k*C), qC))
        qK -= load
    return hist, heat, W, qC, qK
E_, C_, k_ = 1.0, 1.0, 1.7
h, heat, W, qC, qK = pump(E_, C_, k_, 60)
V1, X1 = h[0]
for n in range(1, 6):
    assert abs(h[n][0] - (k_*h[n-1][0] + 2*E_)/(k_ + 1)) < 1e-8
    assert abs(h[n-1][0] - 2*E_*(1 - (k_/(k_ + 1))**n)) < 1e-8
assert abs(heat - (2*k_ + 0.5)*C_*E_**2) < 1e-5, heat
assert abs(W - heat - (0.5*k_*C_*h[-1][0]**2 + 0.5*qC**2/C_)) < 1e-6
h1, *_ = pump(1.0, 1.0, 1.0, 12)
n8 = next(i + 1 for i, (v, _) in enumerate(h1) if v >= 1.99)
# 負荷あり：十分くり返した後の状態 b 直後の電圧
for k2, q in [(1.7, 0.2), (5.0, 0.35)]:
    hl, *_ = pump(1.0, 1.0, k2, 200, load=q)
    assert abs(hl[-1][0] - (2 - q/1.0)) < 1e-6, hl[-1]
# 直接 2E で充電したときの熱
Hdirect = 0.5*k_*C_*(2*E_)**2
assert abs(heat - Hdirect - 0.5*C_*E_**2) < 1e-5
Es, Cs, ks, Vn, ns, qs = sp.symbols('E C k V_n n q', positive=True)
v = sp.symbols('v')
Vnext = sp.solve(sp.Eq(Cs*(v - Es) + ks*Cs*v, Cs*Es + ks*Cs*Vn), v)[0]
Vs = sp.solve(sp.Eq(Cs*(v - Es) + ks*Cs*v, Cs*Es + ks*Cs*(v - qs/(ks*Cs))), v)[0]
vals = [{Es: 1.0, Cs: 1.0, ks: 1.7, Vn: 0.6, ns: 3, qs: 0.2}, {Es: 2.3, Cs: 0.7, ks: 0.4, Vn: 1.1, ns: 5, qs: 0.5}]
check(__file__, [('1', 'V_1', 2*Es/(ks + 1)), ('1', 'Xの電気量', Cs*Es*(1 - ks)/(ks + 1)), ('2', 'V_{n+1}', Vnext),
                 ('3', 'V_n', lambda s: pump(s[Es], s[Cs], s[ks], int(s[ns]))[0][int(s[ns]) - 1][0]),
                 ('3', 'V_∞', 2*Es), ('3', '回数', n8),
                 ('4', 'H', lambda s: pump(s[Es], s[Cs], s[ks], 80)[1]), ('5', 'V_s', Vs)], vals=vals, tol=1e-5)
# 1回目の X の電気量（数値）
assert abs(h[0][1] - C_*E_*(1 - k_)/(k_ + 1)) < 1e-8
