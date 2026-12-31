# 膜つきヤングの実験：正確な経路長（近似なし）で強度を計算し，明線の位置・ずれ・中央の白い明線を数値で求めて照合
import numpy as np, sympy as sp
def intensity(x, lam, d, L, opt):            # opt：S1 側の余分な光路長
    r1 = np.sqrt(L ** 2 + (x - d / 2) ** 2); r2 = np.sqrt(L ** 2 + (x + d / 2) ** 2)
    return np.cos(np.pi * (r2 - r1 - opt) / lam) ** 2
d, L, n, s_obs, lam = 0.50e-3, 1.0, 1.45, 5.4e-3, 5.0e-7
xs = np.linspace(-8e-3, 8e-3, 1600001)
# (3) 白色光：多くの波長の和が最大の位置＝中央の明線 → t を二分法で合わせる
lams = np.linspace(4.0e-7, 7.0e-7, 61)
def white_center(opt):
    I = sum(intensity(xs, l, d, L, opt) for l in lams); return xs[np.argmax(I)]
from scipy.optimize import brentq
t = brentq(lambda tt: white_center((n - 1) * tt) - s_obs, 1e-6, 1e-5, xtol=1e-12)
# (4) 単色光：O に最も近い明線
I = intensity(xs, lam, d, L, (n - 1) * t)
peaks = xs[1:-1][(I[1:-1] > I[:-2]) & (I[1:-1] >= I[2:]) & (I[1:-1] > 0.999)]
x_near = peaks[np.argmin(abs(peaks))]
spacing = np.median(np.diff(peaks))
shift = (n - 1) * t * L / d / spacing
print(t, x_near, spacing, shift)
assert x_near > 0                              # S1 側（x>0）にある
r2 = lambda v: float(f'{v:.2g}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
l_, L_, d_, n_, t_ = sp.symbols('λ L d n t', positive=True)
def num_spacing(sv):
    lv, Lv, dv = (float(sv[k]) for k in (l_, L_, d_))
    xx = np.linspace(-6 * lv * Lv / dv, 6 * lv * Lv / dv, 400001); II = intensity(xx, lv, dv, Lv, 0.0)
    pk = xx[1:-1][(II[1:-1] > II[:-2]) & (II[1:-1] >= II[2:]) & (II[1:-1] > 0.999)]
    return float(np.median(np.diff(pk)))
def num_shift(sv):
    lv, Lv, dv, nv, tv = (float(sv[k]) for k in (l_, L_, d_, n_, t_))
    xx = np.linspace(-3e-3, 3e-3, 600001); return float(xx[np.argmax(sum(intensity(xx, l, dv, Lv, (nv - 1) * tv) for l in np.linspace(4e-7, 7e-7, 31)))])
vals = [{l_: 6.0e-7, L_: 1.2, d_: 0.4e-3, n_: 1.5, t_: 1.5e-6}, {l_: 5.5e-7, L_: 0.8, d_: 0.3e-3, n_: 1.6, t_: 0.9e-6}]
check(__file__, [('1', 'Δx', num_spacing), ('2', 's', num_shift), ('3', 't', r2(t)), ('4', '個数', r2(shift)), ('4', 'x', r2(x_near))], vals=vals, tol=2e-3)
