# PHY-OPT-056 チェレンコフ光の環：壁上の点 r に届く光の到着時刻 t(z)=(a-z)/v+n sqrt(z^2+r^2)/c を数値で最小化し（波面＝最初に届く光），
# 角度・速さ・時刻差を求める
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np
from scipy.optimize import minimize_scalar, brentq
from anscheck import check

def zstar(r, v, n, c, a):
    f = lambda z: (a - z) / v + n * np.hypot(z, r) / c
    res = minimize_scalar(f, bounds=(0.0, 1e3), method='bounded', options={'xatol': 1e-12})
    return res.x, res.fun

c, n, a = 3.0e8, 4 / 3, 8.0
# (1) 角度：任意の r で最小点の幾何から
def cos_th(s):
    z, _ = zstar(2.0, s['v'], s['n'], s['c'], 50.0)
    return z / np.hypot(z, 2.0)
# しきい値：最小点が存在しなくなる（z→∞）速さを二分法で
lo, hi = 1.0e8, 2.9e8
for _ in range(80):
    mid = (lo + hi) / 2
    z, _ = zstar(1.0, mid, n, c, 1e3)
    if z > 999: lo = mid
    else: hi = mid
vth = hi
# (2) 外側の半径 6.0 m が z=a から来るような v
v = brentq(lambda vv: zstar(6.0, vv, n, c, a)[0] - a, 2.3e8, 2.99e8)
b = zstar(3.0, v, n, c, a)[0]
cth = a / np.hypot(a, 6.0)
dt = zstar(6.0, v, n, c, a)[1] - zstar(3.0, v, n, c, a)[1]
def t_of(s):
    # 点 z から出た光が当たる r（その z が最小点になる r）での到着時刻
    v_, n_, c_, a_, z_ = s['v'], s['n'], s['c'], s['a'], s['z']
    r = z_ * np.tan(np.arccos(c_ / (n_ * v_)))
    zz, t = zstar(r, v_, n_, c_, a_)
    assert abs(zz - z_) < 1e-6
    return t
check(__file__, [('1', 'cosθ', cos_th), ('3', 't', t_of)],
      vals=[{'v': 2.6e8, 'n': 4 / 3, 'c': 3.0e8, 'a': 9.0, 'z': 4.0}, {'v': 2.1e8, 'n': 1.5, 'c': 3.0e8, 'a': 6.0, 'z': 2.5}], tol=1e-6,
      skip={('1', '速さ'): '下で照合', ('2', 'cosθ'): '下で照合', ('2', 'v'): '下で照合', ('2', '長さ'): '下で照合', ('3', '差'): '下で照合'})
check(__file__, [('1', '速さ', vth), ('2', 'cosθ', cth), ('2', 'v', v), ('2', '長さ', a - b), ('3', '差', dt)], vals={}, tol=1e-4,
      skip={('1', 'cosθ'): '上で照合', ('3', 't'): '上で照合'})
