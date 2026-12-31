# 蒸発・凝縮のカルノーサイクル：W = mL(1 - T/(T+ΔT)) を ΔT→0 で展開して Δp/ΔT を出し，
# 理想気体の蒸気で積分した厳密な飽和蒸気圧曲線（ln p の式）から沸点を数値で求めて比べる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

m, vg, vl, L, T, dT, mu, R, p = sp.symbols('m v_g v_l L T dT μ R p', positive=True)
dp = sp.Symbol('dp')
sol = sp.solve(sp.Eq(m * (vg - vl) * dp, m * L * (1 - T / (T + dT))), dp)[0]
rate = sp.limit(sol / dT, dT, 0); print('Δp/ΔT =', rate)
rate_ig = sp.simplify(rate.subs({vl: 0, vg: R * T / (mu * p)})); print('理想気体', rate_ig)
num = {mu: 1.8e-2, L: 2.26e6, R: 8.31, T: 373, p: 1.0e5}
r4 = float(rate_ig.subs(num))
# 厳密な曲線 dp/dT = μ L p/(R T^2) を数値積分して p=0.90e5 の温度
so = solve_ivp(lambda TT, y: [1.8e-2 * 2.26e6 * y[0] / (8.31 * TT ** 2)], [373, 360], [1.0e5], dense_output=True, rtol=1e-12)
Tb = brentq(lambda TT: so.sol(TT)[0] - 0.90e5, 360, 373); print('沸点', Tb - 273, '℃  (Δp/ΔT =', r4, ')')
ratio = r4 / (1.0e5 / 373); print('比', ratio)
Lb, Tb_ = sp.symbols('L T')
check(__file__, [('1', 'W', lambda s: s['m'] * (s['v_g'] - s['v_l']) * s['Δ'] * s['p']), ('2', '熱', lambda s: s['m'] * s['L']),
                 ('2', 'Δp/ΔT', lambda s: float(rate.subs({L: s['L'], T: s['T'], vg: s['v_g'], vl: s['v_l']}))),
                 ('3', 'Δp/ΔT', lambda s: float(rate_ig.subs({mu: s['μ'], L: s['L'], p: s['p'], R: s['R'], T: s['T']}))),
                 ('4', 'Δp', float(f'{r4:.2g}')), ('4', '沸点', round(Tb - 273)), ('5', '倍', round(ratio))],
      vals=[{'m': 0.3, 'v_g': 1.7, 'v_l': 0.001, 'Δ': 1.0, 'p': 1e5, 'L': 2.26e6, 'T': 373, 'μ': 0.018, 'R': 8.31},
            {'m': 2.0, 'v_g': 0.5, 'v_l': 0.1, 'Δ': 1.0, 'p': 3e4, 'L': 1e5, 'T': 200, 'μ': 0.03, 'R': 8.3}], tol=1e-6)
assert abs(Tb - 273 - 97) < 0.5 and abs(ratio - 13) < 0.5
