# PHY-OPT-034 干渉で熱膨張を測る：目印での明るさを温度の関数として計算し，明線の通過を数える
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np, sympy as sp
from anscheck import check
def bright(d, lam):        # 2 つの反射光（片方だけ位相 π）の重ね合わせの強さ
    return 1 - np.cos(2 * np.pi * 2 * d / lam)       # = |1 - e^{i 4πd/λ}|^2 / 2
def count(alpha, alr, h, lam, dT, d0):
    T = np.linspace(0, dT, 400001)
    I = bright(d0 - (alpha - alr) * h * T, lam)
    pk = (I[1:-1] > I[:-2]) & (I[1:-1] >= I[2:])
    return int(pk.sum())
# (1) くさびの明線の間隔を数値で
lam, eps = 5.0e-7, 1.0e-4
x = np.linspace(0, 0.05, 2000001); I = bright(1e-6 + eps * x, lam)
pk = x[1:-1][(I[1:-1] > I[:-2]) & (I[1:-1] >= I[2:])]
assert abs(np.mean(np.diff(pk)) - lam / (2 * eps)) < 1e-6
assert abs(bright(lam / 4, lam) - 2) < 1e-12                       # m=0 の明線は 2d=λ/2
# 縞の移動の向き：厚さが一様に減ると，ある明線（一定の d）は d の大きい側へ
d_m = 3 * lam / 4; xa = (d_m - 1e-6) / eps; xb = (d_m - (1e-6 - 2e-8)) / eps
assert xb > xa                                                      # x が大きいほど厚い
# (3) 数え上げ
assert count(2.0e-5, 0, 1.0e-2, 5.0e-7, 50, 2.0e-5 + 1e-9) == 40
assert count(2.05e-5, 5.0e-7, 1.0e-2, 5.0e-7, 50, 2.0e-5 + 1e-9) == 40
# (5)(a) 接触までの温度
r = (2.05e-5 - 5.0e-7) * 1.0e-2
Tc = 2.0e-5 / r
# (5)(b) 本数は d0 によらない
assert count(2.0e-5, 0, 1e-2, 5e-7, 50, 3.0e-5 + 1e-9) == count(2.0e-5, 0, 1e-2, 5e-7, 50, 6.0e-5 + 1e-9) == 40
a, ar, h, L, D, T, N, e = sp.symbols('alpha alpha_r h lambda Delta T N epsilon', positive=True)
Nexpr = 2 * a * h * D * T / L
sets = [{a: 1.3e-5, ar: 4e-7, h: 0.02, L: 6e-7, D: 1.0, T: 30.0, N: 33.0, e: 2e-4}, {a: 2.2e-5, ar: 1e-6, h: 0.015, L: 4.5e-7, D: 1.0, T: 80.0, N: 57.0, e: 5e-5}]
check(__file__, [('1', '明線の間隔', L / (2 * e)), ('2', 'N', Nexpr), ('3', 'α', 40 * 5.0e-7 / (2 * 1.0e-2 * 50)),
                 ('4', 'α', sp.solve(sp.Eq(N, 2 * (a - ar) * h * D * T / L), a)[0]), ('4', 'α の数値', 5.0e-7 + 40 * 5.0e-7 / (2 * 1.0e-2 * 50)),
                 ('5', '温度', Tc)], vals=sets)
