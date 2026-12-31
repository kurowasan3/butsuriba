# PHY-OPT-078：平面での反射波との干渉（実際の経路の長さを正確に計算し，強さの極大を数値で探す）
import numpy as np
from scipy.optimize import brentq

lam, h, L = 600e-9, 0.50e-3, 1.0
def I_A(y):
    d1 = np.hypot(L, y - h); d2 = np.hypot(L, y + h)                 # 直接の経路と，反射（像の光源）の経路
    ph = 2 * np.pi * (d2 - d1) / lam + np.pi
    return abs(1 + np.exp(1j * ph)) ** 2
ys = np.linspace(0, 3e-3, 300001)
I = I_A(ys)
pk = np.array([ys[i] for i in range(1, len(ys) - 1) if I[i] > I[i - 1] and I[i] >= I[i + 1]])
dy = np.mean(np.diff(pk[:4]))
assert I_A(0.0) < 1e-12                                             # O は暗い
# 反射光の届く範囲：ガラス面上の点 x で反射した光線を正確に追う
yr = lambda x: h * (L - x) / x
lo, hi = yr(0.80), yr(0.20)
nb = int(np.sum((pk > lo) & (pk < hi)))
# [B]
H, lb = 100.0, 1.0
def I_B(e):
    ph = 2 * np.pi * 2 * H * np.sin(e) / lb + np.pi
    return abs(1 + np.exp(1j * ph)) ** 2
es = np.linspace(1e-6, 0.03, 300001)
IB = I_B(es)
pkB = np.array([es[i] for i in range(1, len(es) - 1) if IB[i] > IB[i - 1] and IB[i] >= IB[i + 1]])
e1, de = pkB[0], np.mean(np.diff(pkB[:4]))
# (4) 2台並べた場合（位相のずれなし）は ε=0 で極大
assert abs(1 + np.exp(1j * 0)) ** 2 == 4 and I_B(0.0) < 1e-12
# (5) 2つの電波源の和の強弱の大きさが 0 になる最小の w
ec = np.linspace(0.01, 0.02, 2001)
def contrast(w):
    return np.ptp(I_B(ec) + I_B(ec + w))
ws = np.linspace(1e-4, 6e-3, 5901)
cs = np.array([contrast(w) for w in ws])
wmin = ws[np.argmin(cs)]
print(dy, lo, hi, nb, e1, de, wmin, cs.min())
sig = lambda z, k: float(f'{z:.{k-1}e}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'Δy', sig(dy * 1e3, 2)), ('2', '下端', sig(lo * 1e3, 3)), ('2', '上端', sig(hi * 1e3, 2)), ('2', '本数', nb),
                 ('3', 'ε_1', sig(e1, 2)), ('3', 'Δε', sig(de, 2)), ('4', '間隔', 2 * H), ('5', 'w', sig(wmin, 2))], tol=1e-6)
