# PHY-OPT-069：分子の双極子による散乱（定義から SymPy で σ・ℓ，偏光は入射電場の向きを平均して数値で）
import numpy as np, sympy as sp
al, w, E0, e0, c, N, n, lam = sp.symbols('alpha omega E_0 epsilon_0 c N n λ', positive=True)
P = (al * E0) ** 2 * w ** 4 / (12 * sp.pi * e0 * c ** 3)
I = e0 * c * E0 ** 2 / 2
sig = sp.simplify((P / I).subs(al, 2 * e0 * (n - 1) / N).subs(w, 2 * sp.pi * c / lam))
ell = sp.simplify(1 / (N * sig))
# 数値（π は正確な値，答えは2桁）
Lnum = float(ell.subs({N: 2.4e25, n: 1 + 3.0e-4, lam: 5.0e-7}))
# 比（ω^4 の比を P から直接）
ratio = sp.nsimplify(P.subs(w, 2 * sp.pi * c / 450) / P.subs(w, 2 * sp.pi * c / 675))
# 偏光：入射電場を yz 平面内のランダムな向きにとり，散乱方向 u の放射強度 |p|^2 - (p·u)^2 を平均
rng = np.random.default_rng(1)
ph = np.linspace(0, 2 * np.pi, 3600, endpoint=False)   # 入射電場の向きを一様に平均
pv = np.stack([0 * ph, np.cos(ph), np.sin(ph)], 1)
def inten(th):
    u = np.array([np.cos(th), np.sin(th), 0])
    pe = pv - np.outer(pv @ u, u)                   # 放射電場 ∝ p の u に垂直な成分
    return np.mean(pe[:, 2] ** 2), np.mean(pe[:, 0] ** 2 + pe[:, 1] ** 2)   # z 成分の強さ，xy 面内の成分の強さ
Iz90, Ixy90 = inten(np.pi / 2); Iz0, Ixy0 = inten(0.0)
r90 = (Iz90 + Ixy90) / (Iz0 + Ixy0)
Iz60, Ixy60 = inten(np.pi / 3); pol = (Iz60 - Ixy60) / (Iz60 + Ixy60)
print(sig, ell, Lnum, ratio, r90, Ixy90, pol)
assert Ixy90 < 1e-12
s2 = lambda z, k: float(f'{z:.{k-1}e}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', '比', ratio), ('2', 'σ', sig), ('3', 'ℓ', ell),
                 ('3', '数値', s2(Lnum, 2)), ('4', '倍率', round(r90, 3)), ('4', '偏光度', round(pol, 3))],
      vals=[{n: 1.37, N: 2.3, lam: 0.8}, {n: 2.1, N: 0.7, lam: 1.9}], tol=2e-3)
