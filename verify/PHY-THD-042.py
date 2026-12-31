# 管の先端の膜：球冠の幾何から曲率半径を体積の関数として数値で追い，圧力差の最大値を数値最大化して照合
import math, sympy as sp
from scipy.optimize import minimize_scalar
def r_of_height(hc, a):           # 球冠の高さ hc（膜のふくらみ）→ 球の半径
    return (a * a + hc * hc) / (2 * hc)
def dp_max_num(gam, a, surfaces):
    res = minimize_scalar(lambda hc: -surfaces * gam / r_of_height(hc, a), bounds=(1e-9 * a, 5 * a), method='bounded', options={'xatol': 1e-13})
    return -res.fun, res.x
# (1) 半球のつり合い：Δp π r^2 = 2γ 2π r
g_, r_ = sp.symbols('γ r', positive=True); dp = sp.solve(sp.Eq(sp.Symbol('D') * sp.pi * r_ ** 2, 2 * g_ * 2 * sp.pi * r_), sp.Symbol('D'))[0]
gam, a, rho, g, d, gw = sp.symbols('γ a ρ g d γ_w', positive=True)
vals = [{gam: 0.03, a: 4e-4, rho: 1000, g: 9.8, d: 0.03, gw: 0.07, r_: 1e-3}, {gam: 0.02, a: 1e-3, rho: 900, g: 9.7, d: 0.01, gw: 0.05, r_: 2e-3}]
def num(key):
    def f(s):
        G, A, RH, GG, D, GW = (float(s[x]) for x in (gam, a, rho, g, d, gw))
        m2, hc = dp_max_num(G, A, 4); assert abs(hc - A) < 1e-4 * A      # 最大は半球（球冠の高さ＝a）
        m1, _ = dp_max_num(GW, A, 2)
        return {'dpmax': m2, 'hmax': m2 / (RH * GG), 'dp2': RH * GG * D + m1}[key]
    return f
# 数値
G3 = 1.0e3 * 9.8 * 5.0e-4 * 2.0e-2 / 4
Gw = 1.0e3 * 9.8 * (4.9 - 2.0) * 1e-2 * 5.0e-4 / 2
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'Δp', dp.subs(g_, gam)), ('2', 'Δp_max', num('dpmax')), ('2', 'h_max', num('hmax')),
                 ('3', 'γ', float(f'{G3:.2g}')), ('4', "Δp_max'", num('dp2')), ('4', 'γ_w', float(f'{Gw:.2g}'))], vals=vals, tol=1e-5)
