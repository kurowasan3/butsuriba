# PHY-OPT-107 方形導波管：2 つの平面波の和の電場を直接計算して壁の条件を確かめ，分散関係 ω(k_z) を数値微分して速さを出す
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np, sympy as sp
from anscheck import check
c0 = 3.0e8
def field(x, z, t, f, a, th):
    k = 2 * np.pi * f / c0
    return np.sin(k * z * np.cos(th) + k * x * np.sin(th) - 2 * np.pi * f * t) - np.sin(k * z * np.cos(th) - k * x * np.sin(th) - 2 * np.pi * f * t)
# 壁の条件：x=a で全時刻・全 z で 0 になる θ を走査で探す
a_, f_ = 0.025, 1.4e10
ths = np.linspace(1e-4, np.pi / 2 - 1e-4, 200001)
zz, tt = np.meshgrid(np.linspace(0, 0.1, 7), np.linspace(0, 1e-10, 5))
k = 2 * np.pi * f_ / c0
res = np.abs(np.sin(k * a_ * np.sin(ths)))      # field(a)=2 sin(k a sinθ) cos(...)
mins = ths[1:-1][(res[1:-1] < res[:-2]) & (res[1:-1] < res[2:]) & (res[1:-1] < 1e-3)]
for m, th in enumerate(mins, 1):
    assert abs(np.sin(th) - m * (c0 / f_) / (2 * a_)) < 1e-4
    assert np.max(np.abs(field(a_, zz, tt, f_, a_, th))) < 1e-3
assert len(mins) == int(2 * a_ * f_ / c0)
def cutoffs(a, b):
    fs = np.linspace(1e8, 4e10, 400000)
    def count(f):
        return int(np.floor(2 * a * f / c0)) + int(np.floor(2 * b * f / c0))
    n = np.array([count(f) for f in fs[::100]])
    return fs[::100], n
fs, n = cutoffs(0.025, 0.010)
one = fs[n == 1]
lo, hi = one.min(), one.max()
assert abs(lo - 6e9) < 2e7 and abs(hi - 1.2e10) < 2e7
# 速さ：ω(k_z) の数値微分
def speeds(f, a):
    kz = lambda f: np.sqrt((2 * np.pi * f / c0)**2 - (np.pi / a)**2)
    df = f * 1e-6
    vg = 2 * np.pi * 2 * df / (kz(f + df) - kz(f - df))
    return 2 * np.pi / kz(f), 2 * np.pi * f / kz(f), vg
L = 18.0
t10 = L / speeds(10e9, 0.025)[2]; t75 = L / speeds(7.5e9, 0.025)[2]
c, f, f1, a, m = sp.symbols('c f f_1 a m', positive=True)
sets = [{c: 3.0e8, f: 1.0e10, f1: 6.0e9, a: 0.025, m: 1}, {c: 3.0e8, f: 2.0e10, f1: 7.0e9, a: 0.03, m: 2}]
def lg(v): return speeds(v[f], v[c] / (2 * v[f1]))[0]
def vp(v): return speeds(v[f], v[c] / (2 * v[f1]))[1]
def vg(v): return speeds(v[f], v[c] / (2 * v[f1]))[2]
def fm(v): return v[m] * c0 / (2 * v[a])
# 積 v_p v_g
pv = speeds(9e9, 0.025); assert abs(pv[1] * pv[2] / c0**2 - 1) < 1e-6
check(__file__, [('1', 'f_m', fm), ('2', '下限', lo), ('2', '上限', hi),
                 ('3', 'λ_g', lg), ('3', 'v_p', vp), ('3', 'v_g', vg),
                 ('4', '時刻の差', t75 - t10), ('4', '遅れ', t10 - L / c0),
                 ('5', '積', lambda v: speeds(v[f], v[c] / (2 * v[f1]))[1] * speeds(v[f], v[c] / (2 * v[f1]))[2])],
      vals=sets, tol=5e-3)
