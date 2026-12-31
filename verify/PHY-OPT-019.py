# ゾーンプレート：板の上の多数の点からの波を（近似なしの距離で）足し合わせ，F での強さを数値で比べる
import numpy as np, sympy as sp
def field(lam, f, rmax, mask, Nr=200000, refl_shift=None):
    r = (np.arange(Nr) + 0.5) * rmax / Nr; dA = 2 * np.pi * r * (rmax / Nr)
    path = np.sqrt(f ** 2 + r ** 2)
    m = np.floor((path - f) / (lam / 2)).astype(int) + 1        # 輪帯番号（正確な経路差で決める）
    amp = mask(m).astype(float)
    ph = 2 * np.pi * path / lam
    if refl_shift is not None: ph = ph - 2 * np.pi * refl_shift(m) / lam
    return np.abs(np.sum(amp * dA * np.exp(1j * ph) / path))
lam, f = 5.0e-7, 0.50
rm = lambda m, l=lam, ff=f: np.sqrt(m * l * ff)
r100 = rm(100)
odd = lambda m: (m % 2 == 1)
allz = lambda m: np.ones_like(m, dtype=bool)
E_Z = field(lam, f, r100, odd)
E_hole = field(lam, f, r100, allz)
assert E_hole < 0.05 * E_Z                                       # 穴はほぼ暗い
# 反射型：偶数輪帯を h 持ち上げ → 経路 2h 短縮
E_odd_mirror = field(lam, f, r100, odd)
E_M = field(lam, f, r100, allz, refl_shift=lambda m: 2 * (lam / 4) * (m % 2 == 0))
ratio = (E_M / E_odd_mirror) ** 2
E_half = field(lam, f, r100, allz, refl_shift=lambda m: 2 * (lam / 2) * (m % 2 == 0))
assert abs(E_half - E_hole) < 1e-6 * E_Z                         # h=λ/2 は平らな鏡と同じ
# h を走査して最初に最大になる h
hs = np.linspace(0.01, 0.6, 60) * lam
best = hs[np.argmax([field(lam, f, r100, allz, refl_shift=lambda m, h=h: 2 * h * (m % 2 == 0), Nr=40000) for h in hs])]
assert abs(best - lam / 4) < 0.011 * lam
# 別の波長での焦点：光軸上の強さの最大
lam2 = 4.0e-7
zs = np.linspace(0.4, 0.9, 501)
def onaxis(l, z, Nr=60000):
    r = (np.arange(Nr) + 0.5) * r100 / Nr; dA = 2 * np.pi * r * (r100 / Nr)
    zone = np.floor((np.sqrt(f ** 2 + r ** 2) - f) / (lam / 2)).astype(int) + 1   # 板の輪帯は λ, f で作ったもの
    path = np.sqrt(z ** 2 + r ** 2)
    return np.abs(np.sum((zone % 2 == 1) * dA * np.exp(2j * np.pi * path / l) / path))
I = np.array([onaxis(lam2, z) for z in zs]); zbest = zs[np.argmax(I)]
assert abs(zbest - lam * f / lam2) < 0.005
print(ratio, best / lam, zbest)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
r, ff, l, lp, m = sp.symbols("r f λ λ' m", positive=True)
Delta_exact = sp.sqrt(ff ** 2 + r ** 2) - ff
check(__file__, [('1', 'Δ', sp.series(Delta_exact, r, 0, 3).removeO()), ('1', 'r_m', sp.sqrt(m * l * ff)),
                 ('2', 'r_1', float(f'{rm(1):.2g}')), ('2', 'r_100', float(f'{r100:.2g}')),
                 ('3', "f'", l * ff / lp), ('4', 'h', l / 4), ('4', '倍率', round(ratio, 1))],
      vals=[{r: 1e-3, ff: 0.5, l: 5e-7, lp: 4e-7, m: 3}, {r: 2e-3, ff: 0.3, l: 6e-7, lp: 7e-7, m: 7}], tol=1e-6)
