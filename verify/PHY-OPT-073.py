# PHY-OPT-073：エタロンの環（透過率の式を θ について数値で調べ，山の位置・半値幅を直接求める）
import numpy as np
from scipy.optimize import brentq, minimize_scalar

def trans(theta, d, lam, R):
    delta = 4 * np.pi * d * np.cos(theta) / lam
    return 1 / (1 + 4 * R / (1 - R) ** 2 * np.sin(delta / 2) ** 2)

f = 0.50; lam = 500.0e-9; d = 5.000e-3; R = 0.90
# (1) 山（明るい環）を θ の小さい順に：cos を正確に使って探す
th = np.linspace(0, 0.02, 400001)
T = trans(th, d, lam, R)
pk = [i for i in range(1, len(T) - 1) if T[i] > T[i - 1] and T[i] >= T[i + 1] and T[i] > 0.5]
assert trans(0.0, d, lam, R) > 0.999                    # 中心は明るい
r1, r2 = f * np.tan(th[pk[0]]), f * np.tan(th[pk[1]])
# (2) d を 125 nm 広げる
d2 = d + 125e-9
T2 = trans(th, d2, lam, R)
pk2 = [i for i in range(1, len(T2) - 1) if T2[i] > T2[i - 1] and T2[i] >= T2[i + 1] and T2[i] > 0.5]
assert trans(0.0, d2, lam, R) < 0.01                    # 中心は暗い
r21 = f * np.tan(th[pk2[0]])
# 広げると環は外へ：少しだけ広げて1番目の環の位置を比べる
T3 = trans(th, d + 5e-9, lam, R); i3 = [i for i in range(1, len(T3) - 1) if T3[i] > T3[i - 1] and T3[i] >= T3[i + 1] and T3[i] > 0.5]
assert th[i3[0]] > 0 and th[i3[1]] > th[pk[0]]          # 中心の環（m=20000）も次の環（m=19999）も外へ動く
# (3) δ についての半値幅（正確な式で数値的に）
g = lambda e: 1 / (1 + 4 * R / (1 - R) ** 2 * np.sin(e / 2) ** 2) - 0.5
half = brentq(g, 1e-6, 1.0)
Fin = 2 * np.pi / (2 * half)
dl_min = brentq(lambda x: 4 * np.pi * d * x / lam ** 2 - 2 * half, 0, 1e-10, xtol=1e-22)   # δ のずれ = Δδ となる Δλ（4πd/λ² の傾き）
# (4) 0〜0.30 nm を細かく走査して，2つの小数部分に合うものを探す
lam4 = 600.0e-9
FS = lambda dd: lam4 ** 2 / (2 * dd)
cand = []
for x in np.arange(1, 300001) * 1e-15:                  # 1e-15 m 刻み
    fr1 = (x / FS(5.000e-3)) % 1; fr2 = (x / FS(4.000e-3)) % 1
    if abs(fr1 - 0.25) < 1e-4 and abs(fr2 - 0.40) < 1e-4:
        cand.append(x)
cand = np.array(cand)
groups = [cand[0]] + [c for a, c in zip(cand[:-1], cand[1:]) if c - a > 1e-13]
print(r1, r2, r21, Fin, dl_min, groups)
assert len(groups) == 1
sig = lambda z, k: float(f'{z:.{k-1}e}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'r_1', sig(r1 * 1e3, 2)), ('1', 'r_2', sig(r2 * 1e3, 2)), ('2', '半径', sig(r21 * 1e3, 2)),
                 ('3', 'F', round(Fin)), ('3', 'Δλ', sig(dl_min, 2)), ('4', 'Δλ', sig(groups[0] * 1e9, 3))], tol=1e-6)
