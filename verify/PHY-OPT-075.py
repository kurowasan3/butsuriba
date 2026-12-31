# PHY-OPT-075：レーザー流速計（2つの平面波の和の強さを y 方向に並べて縞の間隔を数え，光線を側壁で屈折させて交点を求める）
import numpy as np


def fringe(lam, sin_air, n):
    """液体（屈折率 n）の中の2つの平面波 exp(i k·r) の和の強さを y 方向に数え，縞の間隔を返す"""
    st = sin_air / n; ct = np.sqrt(1 - st ** 2); k = 2 * np.pi * n / lam
    y = np.linspace(0, 200 * lam, 400001)
    I = np.abs(np.exp(1j * k * st * y) + np.exp(-1j * k * st * y)) ** 2
    pk = [i for i in range(1, len(y) - 1) if I[i] > I[i - 1] and I[i] >= I[i + 1]]
    return (y[pk[-1]] - y[pk[0]]) / (len(pk) - 1)


def cross_depth(u, sin_air, n):
    """空気中なら側壁から奥 u で交わる光線が，液体の中で交わる深さ（正確な tan で）"""
    th = np.arcsin(sin_air); th2 = np.arcsin(sin_air / n)
    return u * np.tan(th) / np.tan(th2)


lam, s_, D = 640e-9, 0.080, 10.0e-3
s_air = fringe(lam, s_, 1.0)
# (2) 側壁の間を動かすのに必要なレンズの移動 → n を数値で（小さい角の近似の範囲で一致を見る）
from scipy.optimize import brentq
n_est = brentq(lambda n: D / (cross_depth(1.0, s_, n) / 1.0) - 7.50e-3, 1.0, 2.0)
# (3)(4)
v0 = s_air * 50e3
zeta = brentq(lambda z: 1 - (2 * z / D) ** 2 - 37.5 / 50, 0, D / 2)
lens = brentq(lambda u: cross_depth(u, s_, 4 / 3) - zeta, 0, D)
s_liq = fringe(lam, s_, 4 / 3)
print(s_air, n_est, v0, zeta, lens, s_liq)
assert abs(s_liq / s_air - 1) < 1e-4
sig = lambda z, k: float(f'{z:.{k-1}e}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
V = [{'λ': 0.7, 'θ': 0.3, 'n': 1.5, 'Δ': 0.02}, {'λ': 1.9, 'θ': 0.12, 'n': 1.2, 'Δ': 0.05}]
check(__file__, [('1', 's', lambda v: fringe(v['λ'], np.sin(v['θ']), 1.0)), ('1', '値', sig(s_air * 1e6, 2)),
                 ('2', '移動', lambda v: cross_depth(v['Δ'], 0.01, v['n'])),        # 角が小さい極限
                 ('2', 'n', sig(n_est, 3)), ('3', 'v_0', sig(v0, 2)), ('4', '距離', sig(lens * 1e3, 2)),
                 ('5', 's′', lambda v: fringe(v['λ'], np.sin(v['θ']), v['n']))], vals=V, tol=2e-3)
