# トリウム系列：崩壊の回数を連立方程式で，放射平衡とヘリウムのたまり方を系列の崩壊方程式の数値積分で確かめる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

a, b = sp.symbols('a b')
s = sp.solve([sp.Eq(232 - 4*a, 208), sp.Eq(90 - 2*a + b, 82)], [a, b])
# 実際の系列（主な分岐）：α,β,β,α,α,α,α,β,(β→α または α→β) → α は 6 回，β は 4 回
chain = ['a', 'b', 'b', 'a', 'a', 'a', 'a', 'b', 'b', 'a']
assert chain.count('a') == s[a] == 6 and chain.count('b') == s[b] == 4

ln2 = 0.69; T = 1.4e10
ratio_Ra = 5.7 / T
# 系列の崩壊方程式（年単位，短い核種は 4 日でまとめる）で放射平衡を確かめる
Th = [T, 5.7, 6.1/24/365, 1.9, 3.6/365, 56/3.15e7, 0.15/3.15e7, 10.6/24/365, 61/60/24/365]
alpha = [1, 0, 0, 1, 1, 1, 1, 0, 1]   # 各核種の崩壊で α が出るか（Bi-212 は α か β の後 α：どちらでも α 1回分）
lam = np.log(2) / np.array(Th)
lam_s = np.minimum(lam, 50.0)          # 極端に短い核種は硬い方程式を避けるため 50 /年 に抑える（平衡には影響しない）
def rhs(t, N):
    d = -lam_s * N[:-1]
    d[1:] += lam_s[:-1] * N[:-2]
    He = np.dot(alpha, lam_s * N[:-1])
    return np.append(d, He)
N0 = np.zeros(10); N0[0] = 1.0
sol = solve_ivp(rhs, (0, 400), N0, method='LSODA', rtol=1e-10, atol=1e-22)
N = sol.y[:, -1]
assert abs(N[1] / N[0] - lam[0] / lam[1]) / (lam[0] / lam[1]) < 1e-3          # 400 年で放射平衡
He_rate = np.dot(alpha, lam_s * N[:-1]) / N[0]
assert abs(He_rate / (6 * lam[0]) - 1) < 1e-3
# 途中の核種が無い状態から始めたときの遅れ（年）：平衡のでき方との差の積分 ÷ 平衡のでき方
deficit = (6 * lam[0] * 400 - N[-1]) / (6 * lam[0])
print('遅れ（年）', deficit)
assert 0 < deficit < 60
n_per_year = 6 * ln2 / T * 6.0e23
t = 1.5e-2 * T / (6 * ln2)
t_exact = T / np.log(2) * np.log(1 + 1.5e-2 / 6)            # ヘリウム数 = 6 N (e^{λt}-1)
assert abs(t_exact / (1.5e-2 * T / (6 * np.log(2))) - 1) < 2e-3
check(__file__, [('1', 'α崩壊', 6), ('1', 'β崩壊', 4), ('2', '倍', ratio_Ra), ('3', '個数', n_per_year), ('4', 't', t)], tol=2e-2)
