# 熱交換器：管を N 個の小区間に分けた有限体積の連立一次方程式（向流）と常微分方程式（並流）で出口温度を求める
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def counter(TH, TC, beta, N=4000):
    # 未知数：湯 h_0..h_N（h_0=TH），水 c_0..c_N（c_N=TC）．区間 i で移る熱 = beta/N * (中点の温度差) * W（W=1）
    n = 2 * (N + 1); A = np.zeros((n, n)); b = np.zeros(n); d = beta / N
    H = lambda i: i; Cc = lambda i: N + 1 + i
    r = 0
    A[r, H(0)] = 1; b[r] = TH; r += 1
    A[r, Cc(N)] = 1; b[r] = TC; r += 1
    for i in range(N):
        # h_i - h_{i+1} = d*((h_i+h_{i+1})/2 - (c_i+c_{i+1})/2)
        A[r, H(i)] += 1 - d / 2; A[r, H(i + 1)] += -1 - d / 2; A[r, Cc(i)] += d / 2; A[r, Cc(i + 1)] += d / 2; r += 1
        # c_i - c_{i+1} = 同じ熱
        A[r, Cc(i)] += 1 + d / 2; A[r, Cc(i + 1)] += -1 + d / 2; A[r, H(i)] += -d / 2; A[r, H(i + 1)] += -d / 2; r += 1
    x = np.linalg.solve(A, b)
    return x[H(N)], x[Cc(0)]
def parallel(TH, TC, beta):
    so = solve_ivp(lambda s, y: [-(y[0] - y[1]), (y[0] - y[1])], [0, beta], [TH, TC], rtol=1e-12, atol=1e-12)
    return so.y[0][-1], so.y[1][-1]
T1, T2 = counter(60, 10, 4); print('向流', T1, T2)
b3 = brentq(lambda be: counter(60, 10, be, 1500)[1] - 55, 4, 20); print('β for 55℃', b3, ' 倍', b3 / 4)
P1, P2 = parallel(60, 10, 4); print('並流', P1, P2)
print('長い管', counter(60, 10, 400, 4000), parallel(60, 10, 400))
TH, TC, be = sp.symbols('T_H T_C β')
vals = [{'T_H': 60, 'T_C': 10, 'β': 4}, {'T_H': 90, 'T_C': 25, 'β': 0.7}]
c1 = [counter(v['T_H'], v['T_C'], v['β']) for v in vals]; p1 = [parallel(v['T_H'], v['T_C'], v['β']) for v in vals]
num = lambda arr, k: (lambda s: arr[[i for i, v in enumerate(vals) if v == s][0]][k])
Th_ = lambda s: s['T_H']; Tc_ = lambda s: s['T_C']
check(__file__, [
    ('1', 'Θ', lambda s: num(c1, 0)(s) - s['T_C']), ('1', 'T_1', num(c1, 0)), ('1', 'T_2', num(c1, 1)),
    ('2', 'T_1', T1), ('2', 'T_2', T2), ('3', '倍', b3 / 4),
    ('4', 'T_1', num(p1, 0)), ('4', 'T_2', num(p1, 1)), ('4', '湯の出口', float(f'{P1:.2g}')), ('4', '水の出口', float(f'{P2:.2g}')),
], vals=vals, tol=1e-5)
