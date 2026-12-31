# PHY-OPT-042 回折格子：多数の溝からの波を位相で足し合わせ，明点の向き・個数・最小の偏角を数値で求める
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np, sympy as sp
from scipy.optimize import minimize_scalar
from anscheck import check
d = 1e-3 / 500
def peaks(lam, phi=0.0, Nsl=200):
    th = np.linspace(-np.pi / 2 + 1e-6, np.pi / 2 - 1e-6, 400001)
    ph = 2 * np.pi * d * (np.sin(th) - np.sin(phi)) / lam          # 隣の溝との位相差（入射側＋出射側を独立に組み立て）
    den = np.sin(ph / 2); small = np.abs(den) < 1e-12
    A = np.where(small, 1.0, (np.sin(Nsl * ph / 2) / np.where(small, 1.0, den))**2 / Nsl**2)
    pk = (A[1:-1] > A[:-2]) & (A[1:-1] >= A[2:]) & (A[1:-1] > 0.5)
    return np.sin(th[1:-1][pk])
pA = peaks(6.0e-7)
assert len(pA) == 7
# (2) B の候補：可視で λA と異なり，λA の 2 次と重なるもの
cands = [2 * 6.0e-7 / n for n in range(1, 10) if 3.8e-7 <= 2 * 6.0e-7 / n <= 7.7e-7 and abs(2 * 6.0e-7 / n - 6.0e-7) > 1e-12]
assert len(cands) == 1
lamB = cands[0]
assert np.min(np.abs(peaks(lamB) - 0.6)) < 1e-4
x2 = 1.0 * np.tan(np.arcsin(0.6))
# (3) φ=30° の ±1 次
p30 = peaks(6.0e-7, np.radians(30))
s_p1 = p30[np.argmin(np.abs(p30 - 0.8))]; s_m1 = p30[np.argmin(np.abs(p30 - 0.2))]
assert abs(s_p1 - 0.8) < 1e-4 and abs(s_m1 - 0.2) < 1e-4
wrong = 0.3 / np.cos(np.radians(30)); assert np.min(np.abs(p30 - wrong)) > 0.05     # 誤った式の向きには明点がない
# (4) 偏角を φ で数値的に最小化
def Dmin(lam, dd=d):
    f = lambda phi: np.arcsin(np.sin(phi) + lam / dd) - phi
    r = minimize_scalar(f, bounds=(-np.arcsin(lam / dd) + 1e-9 - 0.0, 0.5), method='bounded', options={'xatol': 1e-12})
    th = np.arcsin(np.sin(r.x) + lam / dd); assert abs(th + r.x) < 1e-5
    return r.fun
assert abs(np.sin(Dmin(6.0e-7) / 2) - 0.15) < 1e-8
dd, Dm = sp.symbols('d D_min', positive=True)
def lam_from(v):   # D_min から逆に λ を探す（数値最小化の逆）
    lo, hi = 1e-9, 1.9 * v[dd]
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if Dmin(m * 1.0, v[dd]) < v[Dm] else (lo, m)
    return lo
check(__file__, [('1', 'd', d), ('1', '明点の数', len(pA)), ('2', 'B の波長', lamB), ('2', 'x', x2),
                 ('3', 'm=+1 の sin(θ)', s_p1), ('3', 'm=-1 の sin(θ)', s_m1),
                 ('4', 'λ', lam_from), ('4', 'sin(D_min/2)', np.sin(Dmin(6.0e-7) / 2))],
      vals=[{dd: 2e-6, Dm: 0.4}, {dd: 1.5e-6, Dm: 0.9}], tol=1e-4)
