# PHY-OPT-059 アンテナ列：各アンテナの電波を遠方の点（有限だが十分遠い距離）で複素数として足し合わせ，強さの最大・零点・別のビームを数値で探す
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from anscheck import check

def field(theta, N, d, lam, delta, R=1e6):
    xs = (np.arange(N) - (N - 1) / 2) * d
    P = np.array([R * np.sin(theta), R * np.cos(theta)])
    r = np.hypot(P[0] - xs, P[1])
    return np.sum(np.exp(1j * (-2 * np.pi * r / lam - np.arange(N) * delta)))
I = lambda th, N, d, lam, delta: abs(field(th, N, d, lam, delta)) ** 2

def phase_diff(s):
    th, d, lam, de = s['θ'], s['d'], s['λ'], s['δ']
    f = [np.exp(1j * (-2 * np.pi * np.hypot(1e6 * np.sin(th) - x, 1e6 * np.cos(th)) / lam - k * de)) for k, x in enumerate([0.0, d])]
    return np.angle(f[1] / f[0])
def beam(s):
    N = 8
    ths = np.linspace(-1.5, 1.5, 6001)
    t0 = ths[np.argmax([I(t, N, s['d'], s['λ'], s['δ']) for t in ths])]
    r = minimize_scalar(lambda t: -I(t, N, s['d'], s['λ'], s['δ']), bounds=(t0 - 1e-3, t0 + 1e-3), method='bounded', options={'xatol': 1e-12})
    return np.sin(r.x)
sets = [{'θ': 0.4, 'd': 0.05, 'λ': 0.1, 'δ': 0.9}, {'θ': -0.2, 'd': 0.03, 'λ': 0.08, 'δ': 1.3}]
lam, d = 0.10, 0.05
delta = brentq(lambda de: np.arcsin(beam({'d': d, 'λ': lam, 'δ': de})) - np.pi / 6, 0.5, 2.5)
s0 = np.arcsin(0.5)
peak = I(s0, 8, d, lam, delta)
# 零点：|field| の極小を探して 0 であることを確かめる
def zero_near(a, b):
    r = minimize_scalar(lambda t: abs(field(t, 8, d, lam, delta)), bounds=(a, b), method='bounded', options={'xatol': 1e-13})
    assert abs(field(r.x, 8, d, lam, delta)) < 1e-4
    return np.sin(r.x)
zl = zero_near(np.arcsin(0.15), np.arcsin(0.35)); zh = zero_near(np.arcsin(0.65), np.arcsin(0.85))
# (3) d=6 cm で別のビームが出る境界の θ0
def extra_beam(sin0, d=0.06):
    de = 2 * np.pi * d * sin0 / lam
    ths = np.linspace(-np.pi / 2, np.pi / 2, 20001)
    vals = np.array([I(t, 8, d, lam, de) for t in ths])
    far = np.abs(np.sin(ths) - sin0) > 0.3
    loc = np.zeros_like(vals, dtype=bool); loc[1:-1] = (vals[1:-1] >= vals[:-2]) & (vals[1:-1] >= vals[2:])
    big = loc & far & (vals > 0.99 * 64)
    return 1.0 if big.any() else -1.0     # 内部に同じ強さの極大（別のビーム）があるか
lo_, hi_ = 0.5, 0.8
for _ in range(25):
    mid = (lo_ + hi_) / 2
    if extra_beam(mid) > 0: hi_ = mid
    else: lo_ = mid
smax = (lo_ + hi_) / 2
check(__file__, [('1', 'Φ', phase_diff), ('1', 'sinθ_0', beam)], vals=sets, tol=1e-5,
      skip={('1', 'δ'): '下で照合', ('2', '強さ'): '下で照合', ('2', '小さい方'): '下で照合', ('2', '大きい方'): '下で照合', ('3', 'sinθ_max'): '下で照合'})
check(__file__, [('1', 'δ', delta), ('2', '強さ', lambda s: peak * s['I_1']), ('2', '小さい方', zl), ('2', '大きい方', zh), ('3', 'sinθ_max', smax)],
      vals=[{'I_1': 1.0}, {'I_1': 2.5}], tol=2e-3, skip={('1', 'Φ'): '上で照合', ('1', 'sinθ_0'): '上で照合'})
