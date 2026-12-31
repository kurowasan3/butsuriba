# PHY-OPT-026 屈折計：すれすれの入射の光をベクトルで追跡し，出射角・測定範囲・傾けた側面を確かめる
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np, sympy as sp
from anscheck import check
def refract(d, nrm, n1, n2):
    """単位ベクトル d が法線 nrm（d と同じ側＝進む向き）の面を n1→n2 で通る．全反射なら None"""
    c = np.dot(d, nrm); t = d - c * nrm; s2 = (n1 / n2) * np.linalg.norm(t)
    if s2 >= 1: return None
    return (n1 / n2) * t + np.sqrt(1 - s2**2) * nrm
def trace(n, N, phi, inc=np.pi / 2 - 1e-9):
    d0 = np.array([np.sin(inc), -np.cos(inc)])            # 試料中を右下へ（上面の法線は -y）
    d1 = refract(d0, np.array([0., -1.]), n, N)
    th0 = np.arcsin(d1[0])
    nb = np.array([np.sin(phi), -np.cos(phi)])             # 側面 BC の外向き法線
    d2 = refract(d1, nb, N, 1.0)
    if d2 is None: return th0, None
    return th0, np.arccos(np.clip(np.dot(nb, d2), -1, 1))
N0 = 1.70
th0, e = trace(1.50, N0, np.pi / 2)
assert abs(np.sin(e) - 0.80) < 1e-6                          # (3) n=1.50 で sin e = 0.80
# (4) 測定範囲：BC から出る最小の n を二分法で
lo, hi = 1.0, 1.69
for _ in range(60):
    m = (lo + hi) / 2
    lo, hi = (m, hi) if trace(m, N0, np.pi / 2)[1] is None else (lo, m)
assert abs(hi - 1.37) < 5e-3
# 境界より内側の光（入射角 < 90°）はより大きい角で出る
assert trace(1.5, N0, np.pi / 2, inc=np.radians(80))[1] > e
# (5)(a) 水は全反射
assert trace(1.33, N0, np.pi / 2)[1] is None
# (5)(b) 傾けた側面
for phi in np.radians([70, 80, 85]):
    t0, ee = trace(1.33, N0, phi)
    assert ee is not None and abs(np.sin(ee) - N0 * np.sin(phi - t0)) < 1e-6
thc = np.arcsin(1 / N0); t0 = np.arcsin(1.33 / N0)
assert trace(1.33, N0, t0 + thc - 1e-3)[1] is not None and trace(1.33, N0, t0 + thc + 1e-3)[1] is None
nn, NN, ee_, ph, t0s = sp.symbols('n N e phi theta_0', positive=True)
def f_sin_e(v):  # 数値で追跡した出射角
    return np.sin(trace(v[nn], v[NN], np.pi / 2)[1])
def f_n(v):      # e から逆に n を探す
    target = np.sin(v[ee_]); lo, hi = np.sqrt(v[NN]**2 - 1) + 1e-9, v[NN] - 1e-9
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if np.sin(trace(m, v[NN], np.pi / 2)[1]) > target else (lo, m)
    return lo
def f5(v):
    th = np.arcsin(v[nn] / v[NN]); _, ex = trace(v[nn], v[NN], v[ph])
    assert abs(th - v[t0s]) < 1e-12
    return np.sin(ex)
sets = []
for n_, N_, e_, phi_ in [(1.45, 1.62, 0.6, 1.3), (1.52, 1.75, 0.9, 1.45)]:
    sets.append({nn: n_, NN: N_, ee_: e_, ph: phi_, t0s: float(np.arcsin(n_ / N_))})
check(__file__, [('1', 'sin(θ_0)', lambda v: np.sin(trace(v[nn], v[NN], np.pi / 2)[0])), ('2', 'sin(e)', f_sin_e), ('2', 'n', f_n),
                 ('3', 'n', np.sqrt(N0**2 - 0.8**2)), ('4', 'n の下限', hi), ('5', 'sin(e)', f5)], vals=sets, tol=5e-3)
