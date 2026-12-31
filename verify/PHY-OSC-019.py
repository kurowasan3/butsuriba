# ばね上の板Aに落ちたB：衝突→一体の単振動→分離→Bの投げ上げ を数値積分で追い、SymPy の式と照合
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
M, m, k, g, H = sp.symbols('M m k g H', positive=True)
V = m * sp.sqrt(2 * g * H) / (M + m)
yn = M * g / k                                       # 自然長の位置（Aのつり合いが原点）
yc = sp.solve(sp.Eq(-k * (sp.Symbol('y') - yn) - (M + m) * g, 0), sp.Symbol('y'))[0]
E = sp.Rational(1, 2) * (M + m) * V**2 + sp.Rational(1, 2) * k * (0 - yc)**2   # 中心まわりのエネルギー
A0 = sp.sqrt(2 * E / k)
Hc = sp.solve(sp.Eq(yc + A0, yn), H)[0]
u2 = (2 * E - k * (yn - yc)**2) / (M + m)
yB = yn + u2 / (2 * g)
A1 = sp.sqrt(yn**2 + u2 * M / k)                    # Aだけ：中心0
ratio = sp.limit(yB / H, H, sp.oo)

def sim(Mv, mv, kv, Hv, gv=9.8):
    V0 = mv * np.sqrt(2 * gv * Hv) / (Mv + mv)
    f = lambda t, s: [s[1], -kv * (s[0] - Mv * gv / kv) / (Mv + mv) - gv]
    ev = lambda t, s: s[0] - Mv * gv / kv; ev.terminal = True; ev.direction = 1
    r = solve_ivp(f, [0, 20], [0, -V0], events=ev, rtol=1e-12, atol=1e-14)
    if not r.t_events[0].size: return None
    y0, uu = r.y_events[0][0]
    fa = lambda t, s: [s[1], -kv * (s[0] - Mv * gv / kv) / Mv - gv]
    ra = solve_ivp(fa, [0, 2 * np.pi * np.sqrt(Mv / kv)], [y0, uu], rtol=1e-12, atol=1e-14, max_step=1e-3)
    return uu, y0 + uu**2 / (2 * gv), max(ra.y[0])
Mv, mv, kv = 1.0, 1.0, 50.0
uu, top, Atop = sim(Mv, mv, kv, 9 * mv * 9.8 / kv)
s4 = {M: Mv, m: mv, k: kv, g: 9.8, H: 9 * mv * 9.8 / kv}
assert abs(uu - float(sp.sqrt(u2).subs(s4))) < 1e-7 and abs(top - float(yB.subs(s4))) < 1e-7 and abs(Atop - float(A1.subs(s4))) < 1e-5
for Mv, mv in ((2.0, 0.7), (0.5, 1.5)):
    hc = float(Hc.subs({M: Mv, m: mv, k: kv, g: 9.8}))
    assert sim(Mv, mv, kv, hc * 0.999) is None and sim(Mv, mv, kv, hc * 1.001) is not None
    big = 1e4
    _, top, _ = sim(Mv, mv, kv, big)
    assert abs(top / big - (mv / (Mv + mv))**2) < 1e-3

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{M: 1.3, m: 0.6, k: 40, g: 9.8, H: 0.8}, {M: 0.4, m: 1.1, k: 120, g: 9.8, H: 2.3}]
s4v = [{M: 0.7, m: 0.7, k: 30, g: 9.8, H: 9 * 0.7 * 9.8 / 30}, {M: 2.1, m: 2.1, k: 75, g: 9.8, H: 9 * 2.1 * 9.8 / 75}]
check(__file__, [('1', 'V', V), ('1', '自然の長さの y', yn), ('2', 'y_c', yc), ('2', 'A_0', A0),
                 ('5', 'y_B/H', ratio)], vals=vals,
      skip={('4', 'u'): 'M=m の値の組で別に照合', ('4', 'y_B'): '同上', ('4', 'A_1'): '同上'})
check(__file__, [('4', 'u', sp.sqrt(u2)), ('4', 'y_B', yB), ('4', 'A_1', A1)], vals=s4v,
      skip={('1', 'V'): '別の呼び出しで照合', ('1', '自然の長さの y'): '同上', ('2', 'y_c'): '同上', ('2', 'A_0'): '同上', ('5', 'y_B/H'): '同上'})
