# PHY-OPT-043 2 つの星の明るさの相関：平面波の電場を直接足して明るさをつくり，φ をたくさん乱数でとって平均する
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np, sympy as sp
from anscheck import check
rng = np.random.default_rng(1)
phis = np.linspace(0, 2 * np.pi, 4000, endpoint=False)          # 一様分布（等間隔の標本で平均）
def I_at(x, lam, alpha, IA, IB, phi, psi=0.0):
    k = 2 * np.pi / lam
    a = np.sqrt(IA) * np.exp(1j * (k * x * np.sin(alpha / 2) + psi))                 # A の光（複素振幅）
    b = np.sqrt(IB) * np.exp(1j * (-k * x * np.sin(alpha / 2) - phi + psi))           # B の光
    return np.abs(a + b)**2
def g_num(lam, alpha, IA, IB, D, x1=0.37, psi1=None, psi2=None):
    p1 = 0 if psi1 is None else psi1; p2 = 0 if psi2 is None else psi2
    I1 = I_at(x1, lam, alpha, IA, IB, phis, p1); I2 = I_at(x1 + D, lam, alpha, IA, IB, phis, p2)
    return np.mean(I1 * I2) / (np.mean(I1) * np.mean(I2)), np.mean(I1)
# (1) 瞬間の縞の間隔
lam, al = 4.0e-7, 5.0e-8
x = np.linspace(0, 40, 400001); I = I_at(x, lam, al, 1.0, 0.5, 0.3)
pk = x[1:-1][(I[1:-1] > I[:-2]) & (I[1:-1] >= I[2:])]
assert abs(np.mean(np.diff(pk)) - lam / al) < 1e-3
# (4) g の最小の位置と最大値
Ds = np.linspace(0, 6, 6001); gs = np.array([g_num(lam, al, 1.0, 2 / 3, D)[0] for D in Ds])
assert abs(gs[0] - 1.48) < 1e-9 and abs(Ds[np.argmin(gs)] - 4.0) < 2e-3
# r を数値で解く（暗い方/明るい方）
from scipy.optimize import brentq
r4 = brentq(lambda r: g_num(lam, al, 1.0, r, 0.0)[0] - 1.48, 1e-3, 1.0)
alpha4 = lam / (2 * Ds[np.argmin(gs)])          # 最小の位置は縞の半分の間隔
# (5)(a) 各検出器に共通の位相のずれ：乱数で変えても g は同じ
for _ in range(3):
    p1, p2 = rng.uniform(0, 2 * np.pi, len(phis)), rng.uniform(0, 2 * np.pi, len(phis))
    assert abs(g_num(lam, al, 1.0, 0.4, 1.3, psi1=p1, psi2=p2)[0] - g_num(lam, al, 1.0, 0.4, 1.3)[0]) < 1e-12
# 光そのものを重ねる場合：ψ1-ψ2 が乱れると縞（x による変化）が消える
E1 = lambda psi: np.exp(1j * psi); xs = np.linspace(0, 1, 50)
vis = np.ptp([np.mean(np.abs(E1(p1) + np.exp(1j * (2 * np.pi * xx) + 1j * p2))**2) for xx in xs])
assert vis < 0.2
# (5)(b) r→0 で g→1
assert abs(g_num(lam, al, 1.0, 1e-8, 1.7)[0] - 1) < 1e-7
L, A, D, r, IA, IB = sp.symbols('lambda alpha D r I_A I_B', positive=True)
sets = [{L: 5e-7, A: 3e-8, D: 2.7, r: 0.3, IA: 1.2, IB: 0.36}, {L: 6e-7, A: 1e-7, D: 1.1, r: 1.7, IA: 0.5, IB: 0.85}]
check(__file__, [('1', 'Λ', L / A), ('2', '平均', lambda v: g_num(v[L], v[A], v[IA], v[IB], 0.0)[1]),
                 ('3', 'g', lambda v: g_num(v[L], v[A], 1.0, v[r], v[D])[0]), ('4', 'α', alpha4), ('4', '何倍か', r4)],
      vals=sets, tol=2e-3)
