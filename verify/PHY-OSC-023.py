# 台車につるした振り子：床から見た小球の運動（糸の張力 ≈ mg、水平加速度 = -gθ）を数値積分して照合
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
a, g, l, t, t1, V, D = sp.symbols('a g l t t_1 V D', positive=True)
w = sp.sqrt(g / l); T = 2 * sp.pi / w
th = sp.Function('th')
sol = sp.dsolve(sp.Eq(l * th(t).diff(t, 2), -g * th(t) - a), th(t), ics={th(0): 0, th(t).diff(t).subs(t, 0): 0}).rhs
amp = sp.sqrt(sol.subs(t, t1)**2 + (sol.diff(t).subs(t, t1) / w)**2)
amp_s = 2 * a / g * sp.sin(w * t1 / 2)
for v in ({a: 1, g: 9.8, l: 0.7, t1: 0.3}, {a: 2, g: 9.8, l: 1.3, t1: 1.9}):
    assert abs(float((amp - amp_s).subs(v))) < 1e-12
t1min = sp.nsolve(amp_s.subs({a: 1, g: 1, l: 1}), t1, 6.0)
assert abs(t1min - 2 * np.pi) < 1e-10

# 床から見た数値モデル：台車の位置 X(t)、小球の位置 xb。θ = (xb - X)/l、小球の水平加速度 = -g θ
def run(segs, gv=9.8, lv=0.8):
    # segs = [(区間の終わりの時刻, 台車の加速度, 区間の終わりでの台車の速度の段差)]
    y = [0.0, 0.0, 0.0, 0.0]; t0 = 0.0; out = []
    for (tj, acc, dv) in segs:
        f = lambda tt, y, acc=acc: [y[1], acc, y[3], -gv * (y[2] - y[0]) / lv]
        r = solve_ivp(f, [t0, tj], y, rtol=1e-12, atol=1e-14, max_step=1e-3)
        out.append(r); y = list(r.y[:, -1]); y[1] += dv; t0 = tj
    return out, y
gv, lv, av = 9.8, 0.8, 0.5
wv = np.sqrt(gv / lv); Tv = 2 * np.pi / wv; Dv = 2.7 * av * Tv**2
tc = (Dv - av * Tv**2) / (av * Tv)
out, y = run([(Tv, av, 0), (Tv + tc, 0, 0), (2 * Tv + tc, -av, 0)])
assert abs(y[0] - Dv) < 1e-6 and abs(y[1]) < 1e-9
thv = (y[2] - y[0]) / lv; thd = (y[3] - y[1]) / lv
assert abs(thv) < 1e-7 and abs(thd) < 1e-7                          # 止まった後に揺れない
thmax = max(max(abs((r.y[2] - r.y[0]) / lv)) for r in out)
assert abs(thmax - 2 * av / gv) < 1e-5
# (4) 速度の段差 V、t2 = T/2 で再び V
Vv = 0.3
out, y = run([(1e-12, 0, Vv), (Tv / 2, 0, 0)])
r = out[-1]; ampn = max(abs((r.y[2] - r.y[0]) / lv))
assert abs(ampn - Vv / np.sqrt(gv * lv)) < 1e-5
out, y = run([(1e-12, 0, Vv), (Tv / 2, 0, Vv), (3 * Tv, 0, 0)])
assert max(abs((out[-1].y[2] - out[-1].y[0]) / lv)) < 1e-7

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
Tq = sp.Symbol('T', positive=True)
mk = lambda av, gv, lv, tv, t1v, Vv, Dv: {a: av, g: gv, l: lv, t: tv, t1: t1v, V: Vv, D: Dv, sp.Symbol('omega'): float(sp.sqrt(gv / lv)), Tq: float(2 * sp.pi * sp.sqrt(lv / gv))}
vals = [mk(0.5, 9.8, 0.8, 0.37, 0.9, 0.3, 4.0), mk(1.7, 9.8, 2.2, 1.3, 2.1, 1.1, 30.0)]
check(__file__, [('1', 'θ_e', -a / g), ('2', 'θ', sol), ('2', '振幅', amp), ('2', 't_1 の最小値', T),
                 ('3', '所要時間', 2 * T + (D - a * T**2) / (a * T)), ('3', '|θ| の最大値', 2 * a / g),
                 ('4', '振幅', V / (l * w)), ('4', 't_2 の最小値', sp.pi / w)], vals=vals)
