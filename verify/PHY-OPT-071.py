# PHY-OPT-071：ガラス玉の再帰反射（球面での屈折をベクトルで厳密に追跡し，光軸に近い光線の極限をとる）
import numpy as np
from scipy.optimize import brentq


def refr(u, N, n1, n2):
    """N：入射側を向く単位法線"""
    ci = -u @ N; eta = n1 / n2
    k = 1 - eta ** 2 * (1 - ci ** 2)
    return eta * u + (eta * ci - np.sqrt(k)) * N


def focus(n, r, h=1e-5):
    """高さ h の平行光線が光軸を横切る点の，入射側の頂点からの距離"""
    p = np.array([-np.sqrt(r * r - h * h), h]); u = np.array([1.0, 0.0])
    v = refr(u, p / r, 1, n)
    t = -p[1] / v[1]
    return p[0] + t * v[0] + r


def retro(n, r, h):
    """入射側で屈折→後ろの球面（鏡）で反射→入射側で屈折して出る光線の向き"""
    p = np.array([-np.sqrt(r * r - h * h), h]); u = np.array([1.0, 0.0])
    v = refr(u, p / r, 1, n)
    t = -2 * (p @ v); q = p + t * v                 # 球との2つ目の交点
    N = q / r; w = v - 2 * (v @ N) * N              # 鏡で反射
    t = -2 * (q @ w); s = q + t * w
    return refr(w, -s / r, n, 1)                   # 出る点の法線（玉の内側＝入射側を向く）


nb = brentq(lambda n: focus(n, 1.0) - 2.0, 1.2, 3.5)
for h in (1e-3, 1e-2):
    out = retro(2.0, 1.0, h)
    assert out[0] < 0 and abs(out[1] / out[0]) < 10 * h ** 2   # 逆向きで平行（ずれは h の高次）
ratio = 0.50 / 0.025 ** 2
Dcar = (1.20 - 0.60) / 0.025; Dtr = (2.40 - 1.00) / 0.025
print(nb, ratio, Dcar, Dtr)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'b', lambda s: focus(s['n'], s['r'])), ('1', 'n', nb), ('3', '比', ratio), ('4', '乗用車', Dcar), ('4', 'トラック', Dtr)],
      vals=[{'n': 1.7, 'r': 1.3}, {'n': 2.6, 'r': 0.4}], tol=1e-6)
