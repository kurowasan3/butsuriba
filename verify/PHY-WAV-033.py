# 管の中の2つのスピーカー：各点の振動を複素振幅（回転ベクトル）の和で求め，その絶対値を振幅とする．
# (2) は (d, δ) の格子を調べて条件を満たす最小の d を探す
import numpy as np, sympy as sp
from scipy.optimize import minimize
a, d, lam, de, x, f, v = sp.symbols('a d lamda delta x f v', positive=True)


def amp(av, dv, lv, dlt, xv):
    k = 2*np.pi/lv
    return abs(av*np.exp(-1j*k*np.abs(xv)) + av*np.exp(-1j*(dlt + k*np.abs(xv - dv))))


g = lambda sv, k: float(sv[k])
AR = lambda sv: amp(g(sv, a), g(sv, d), g(sv, lam), g(sv, de), g(sv, d) + 3.7)
AL = lambda sv: amp(g(sv, a), g(sv, d), g(sv, lam), g(sv, de), -2.9)
mid = lambda sv: amp(g(sv, a), g(sv, lam)/4, g(sv, lam), np.pi/2, g(sv, x))
# (2)：A_L=0, A_R=2a となる (d, δ) を，d の小さい順に格子＋局所最適で探す
def best():
    lv = 1.0
    D, E = np.meshgrid(np.linspace(0.001, 1.0, 1000), np.linspace(0, 2*np.pi, 1000, endpoint=False), indexing='ij')
    err = amp(1, D, lv, E, -1.3)**2 + (amp(1, D, lv, E, D + 1.1) - 2)**2
    ok = np.argwhere(err < 1e-3)
    i, j = min(ok, key=lambda ij: (D[tuple(ij)], err[tuple(ij)]))
    r = minimize(lambda p: amp(1, p[0], lv, p[1], -1.3)**2 + (amp(1, p[0], lv, p[1], p[0] + 1.1) - 2)**2, [D[i, j], E[i, j]], method='Nelder-Mead',
                 options={'xatol': 1e-12, 'fatol': 1e-16})
    return r.x[0], r.x[1] % (2*np.pi)
dmin, demin = best()
# (4)：遅れ τ=d/v → δ = 2π f d/v
AL4 = lambda sv: amp(g(sv, a), g(sv, d), g(sv, v)/g(sv, f), 2*np.pi*g(sv, f)*g(sv, d)/g(sv, v), -1.0)
from scipy.optimize import brentq
zeros = [brentq(lambda F: np.cos(2*np.pi*F*0.17/340), lo, lo + 900) for lo in (100, 1100)]
E1000 = (amp(1, 0.17, 0.34, np.pi, 1.0)**2 + amp(1, 0.17, 0.34, np.pi, -1.0)**2)/(2*(1**2 + 1**2))
print(dmin, demin, zeros, E1000)
vals = [{a: 1.3, d: 0.37, lam: 1.1, de: 0.8, x: 0.11, f: 410.0, v: 340.0}, {a: 0.6, d: 1.9, lam: 0.7, de: 4.1, x: 0.05, f: 130.0, v: 300.0}]
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'A_R', AR), ('1', 'A_L', AL), ('3', '振幅', mid), ('4', 'A_L', AL4)], vals=vals, tol=1e-6,
      skip={('2', 'd'): '下で照合', ('2', 'δ'): '下で照合', ('4', '低いほう'): '下で照合', ('4', '2番目'): '下で照合', ('5', '倍'): '下で照合'})
check(__file__, [('2', 'd', dmin), ('2', 'δ', demin), ('4', '低いほう', zeros[0]), ('4', '2番目', zeros[1]), ('5', '倍', E1000)],
      vals={lam: 1.0}, tol=1e-4,
      skip={('1', 'A_R'): '上で照合', ('1', 'A_L'): '上で照合', ('3', '振幅'): '上で照合', ('4', 'A_L'): '上で照合'})
