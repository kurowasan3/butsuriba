# PHY-WAV-003 弦の共振：差分法で弦の固有振動数を数値で求め（質点列モデル），共振の振動数・線密度・質量を確かめる
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np
from scipy.linalg import eigh_tridiagonal
from anscheck import check
g = 9.8
def modes(length, T, rho, N=1400, pin=None):
    """両端固定の弦（質点 N-1 個）．pin の位置の点も固定できる．固有振動数を小さい順に返す"""
    h = length / N; x = np.arange(1, N) * h
    keep = np.ones(N - 1, bool)
    if pin is not None: keep[np.argmin(np.abs(x - pin))] = False
    # 固定点で弦を分けて，それぞれの区間の固有値を合わせる
    fs = []; idx = np.where(keep)[0]; segs = np.split(idx, np.where(np.diff(idx) > 1)[0] + 1)
    for s in segs:
        n = len(s); d = np.full(n, 2 * T / (rho * h * h)); e = np.full(n - 1, -T / (rho * h * h))
        w2 = eigh_tridiagonal(d, e, eigvals_only=True, select='i', select_range=(0, min(n - 1, 12)))
        fs += list(np.sqrt(w2) / (2 * np.pi))
    return np.sort(fs)
ell = 0.70
# (1) 隣り合う共振 150, 200 → 基本 50
f1 = 200 - 150; v = 2 * ell * f1; n150 = 150 / f1
rho = 0.50 * g / v**2
fs = modes(ell, 0.50 * g, rho)
assert abs(fs[0] - 50) < 0.05 and abs(fs[2] - 150) < 0.2 and abs(fs[3] - 200) < 0.3
low = [f for f in fs if f < 149]; assert len(low) == 2 and abs(low[1] - 100) < 0.1
# (3) 120, 160 → 質量
Mx = (2 * ell * (160 - 120))**2 * rho / g
fsx = modes(ell, Mx * g, rho); assert abs(fsx[2] - 120) < 0.2 and abs(fsx[3] - 160) < 0.3
ratio = (2 * ell * 150 / 2)**2 * rho / g / 0.50
assert abs(modes(ell, ratio * 0.50 * g, rho)[1] - 150) < 0.2
# (4)(a) 軽く触れる：P が節になる AB 間の固有振動（全体の固有モードのうち P で振幅 0 のもの）
xP = 0.28
cand = [n * f1 for n in range(1, 9) if abs(np.sin(n * np.pi * xP / ell)) < 1e-9 and n * f1 <= 400]
assert cand == [250]
# 別の見方：P で固定した弦の 2 つの区間の固有振動数のうち，両方の区間に共通なもの（1 本の弦として振動できる）
fA = modes(xP, 0.50 * g, rho, N=2000); fB = modes(ell - xP, 0.50 * g, rho, N=3000)
common = [a for a in fA if a <= 400 and np.min(np.abs(fB - a)) < 0.3]
assert len(common) == 1 and abs(common[0] - 250) < 0.3
# (4)(b) 強く押さえる：AP 間だけ
fb = [f for f in fA if f <= 400]
assert len(fb) == 3 and all(abs(a - b) < 0.3 for a, b in zip(fb, [125, 250, 375]))
check(__file__, [('1', '腹の数', n150), ('1', '速さ', v), ('2', 'ρ', rho), ('3', '質量', Mx), ('3', '何倍か', ratio),
                 ('4', '(a) の振動数', cand[0])], tol=1e-6)
