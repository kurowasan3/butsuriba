# ばねでつないだ2物体と壁：壁での弾性衝突をイベントで処理して数値積分し、SymPy で出した式と照合
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
M, m, k, v0 = sp.symbols('M m k v_0', positive=True)
VG = (m * v0 - M * v0) / (M + m)
mu = M * m / (M + m)
w = sp.sqrt(k / mu)
smax = sp.sqrt(mu * (2 * v0)**2 / k)                   # 相対運動のエネルギー → 縮みの最大値
t = sp.symbols('t', positive=True)
xB = VG * t - M / (M + m) * (-2 * v0 / w * sp.sin(w * t))
xBe = xB.subs(M, m)
t1 = sp.nsolve(xBe.subs({m: 1, k: 1, v0: 1}), t, 2.2)
assert abs(t1 - float(sp.pi / sp.sqrt(2))) < 1e-12
t1s = sp.pi * sp.sqrt(m / (2 * k))
dmax = sp.maximum(xBe.subs({m: 1, k: 1, v0: 1}), t, sp.Interval(0, sp.pi / sp.sqrt(2)))
frac = (sp.Rational(1, 2) * (M + m) * VG**2) / (sp.Rational(1, 2) * (M + m) * v0**2)

def sim(Mv, mv, kv, T, vv=1.0, L0=1.0):
    # 状態 [xB, xA, vB, vA]。はじめ B が壁に当たった直後
    f = lambda t, y: [y[2], y[3], kv * (y[1] - y[0] - L0) / mv, -kv * (y[1] - y[0] - L0) / Mv]
    ev = lambda t, y: y[0]; ev.terminal = True; ev.direction = -1
    y, t0, hits = [0.0, L0, vv, -vv], 0.0, [0.0]
    while t0 < T:
        r = solve_ivp(f, [t0, T], y, events=ev, rtol=1e-12, atol=1e-13, max_step=0.01)
        if r.status == 1:
            t0 = r.t_events[0][0]; y = list(r.y_events[0][0]); y[0] = 0.0; y[2] = -y[2]; hits.append(t0)
            if len(hits) > 50: break
        else:
            return hits, r.y[:, -1], r
    return hits, y, None
hits, yend, _ = sim(1.0, 1.0, 1.0, 20)
assert len(hits) == 2 and abs(hits[1] - np.pi / np.sqrt(2)) < 1e-8 and abs(yend[2] - 1) < 1e-8 and abs(yend[3] - 1) < 1e-8
hits, yend, r = sim(1.0, 3.5, 2.0, 60)                  # m>3M
assert len(hits) == 1
vgn = (3.5 * r.y[2] + 1.0 * r.y[3]) / 4.5
assert abs(vgn - 2.5 / 4.5).max() < 1e-8
hits, yend, _ = sim(1.7, 1.0, 1.0, 20)                  # M>m
assert len(hits) >= 2 and hits[1] < np.pi / np.sqrt(1.0 * 2.7 / 1.7)
# 縮みの最大値
f = lambda t, y: [y[2], y[3], (y[1] - y[0] - 1) / 0.6, -(y[1] - y[0] - 1) / 1.3]
r = solve_ivp(f, [0, 3], [0, 1, 1, -1], rtol=1e-12, atol=1e-13, max_step=1e-4)
assert abs(-(r.y[1] - r.y[0] - 1).min() - float(smax.subs({M: 1.3, m: 0.6, k: 1, v0: 1}))) < 1e-6

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{M: 1.3, m: 0.6, k: 40, v0: 2.0}, {M: 0.4, m: 2.1, k: 7, v0: 0.3}]
check(__file__, [('1', 'V_G', VG), ('1', 'ばねの長さの時間変化率', -2 * v0), ('2', 'ω', w), ('2', '縮みの最大値', smax),
                 ('3', 't_1', t1s), ('3', '距離の最大値', v0 * sp.sqrt(m / k) * dmax), ('3', 'A の速度', v0), ('3', 'B の速度', v0),
                 ('4', '割合', frac)], vals=vals)
