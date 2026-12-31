# PHY-SND-013 動く壁での反射：反射点（対称性から中点の真上）に音が届く時刻を厳密に解き，O に届く時刻の間隔から振動数を求める
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np, sympy as sp
from scipy.optimize import brentq
from anscheck import check
def arrival(te, a, y0, w, V):
    tr = brentq(lambda t: V * (t - te) - np.hypot(a, y0 + w * t), te, te + 1e4, xtol=1e-14, rtol=1e-15)
    return tr, tr + np.hypot(a, y0 + w * tr) / V
def freqs(f0, a, y, w, V):
    """壁が y にある時刻 0 付近で反射する音について，壁が受ける振動数と O に届く振動数"""
    # 時刻 0 に反射する音の出た時刻
    te0 = -np.hypot(a, y) / V
    dT = min(0.1, 1e-3 * y / w)
    t1 = arrival(te0, a, y, w, V); t2 = arrival(te0 + dT, a, y, w, V)
    return dT / (t2[0] - t1[0]) * f0, dT / (t2[1] - t1[1]) * f0
# 停止した壁：経路と時間差
a_, y_, V_ = 4.0, 3.0, 340.0
_, ta = arrival(0.0, a_, y_, 0.0, V_)
assert abs(ta * V_ - 2 * np.hypot(a_, y_)) < 1e-9
# (4) うなり 6.0 Hz → y を数値で
fb = lambda y, w=1.0: 1700 - freqs(1700, 4.0, y, w, 340.0)[1]
y4 = brentq(lambda y: fb(y) - 6.0, 0.5, 20)
assert abs(y4 - 3.0) < 0.02                                   # 1 次の近似との差は (w/V) 程度
# うなりの回数：壁を動かして O に届く反射音と直接音の位相差の変化を数える（壁の速さが途中で変わっても同じ）
def nbeats(profile):
    # 反射音の到着時刻 → その音を出した時刻；直接音との位相差 = f0 * (遅れ)
    T = np.linspace(0, 1, 20001); ys = profile(T)
    lag = 2 * np.hypot(4.0, ys) / 340.0                       # 準静的（w≪V）
    return (lag[-1] - lag[0]) * 1700
assert abs(nbeats(lambda T: 3.0 + 4.5 * T) - 35) < 1e-9 and abs(nbeats(lambda T: 3.0 + 4.5 * T**2) - 35) < 1e-9
# (5)(b) 壁に平行な動き：経路の長さは変わらない（反射点が動くだけ）→ 振動数は f0
# (5)(a) y→∞
lim = 1700 - freqs(1700, 4.0, 1e5, 0.01, 340.0)[1]; assert abs(lim / (2 * 1700 * 0.01 / 340) - 1) < 1e-3
f0, a, y, w, V = sp.symbols('f_0 a y w V', positive=True)
sets = [{f0: 1700.0, a: 4.0, y: 3.0, w: 1e-3, V: 340.0}, {f0: 500.0, a: 2.0, y: 7.0, w: 2e-3, V: 330.0}]
check(__file__, [('1', '経路の長さ', lambda s: arrival(0.0, s[a], s[y], 0.0, s[V])[1] * s[V]),
                 ('1', '時間', lambda s: arrival(0.0, s[a], s[y], 0.0, s[V])[1] - 2 * s[a] / s[V]),
                 ('2', '壁が受ける振動数', lambda s: freqs(s[f0], s[a], s[y], s[w], s[V])[0]),
                 ('2', 'f_R', lambda s: freqs(s[f0], s[a], s[y], s[w], s[V])[1]),
                 ('2', 'f_b', lambda s: s[f0] - freqs(s[f0], s[a], s[y], s[w], s[V])[1]),
                 ('4', 'y', round(y4, 1)), ('4', '回数', round(nbeats(lambda T: 3.0 + 4.5 * T))),
                 ('5', 'f_b の極限', lambda s: s[f0] - freqs(s[f0], s[a], 1e5, s[w], s[V])[1])],
      vals=sets, tol=2e-5)
