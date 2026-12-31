# 地殻の定常温度：k T'' = -A，T(0)=T_0，k T'(H)=q_m を差分法（連立一次方程式）で解いて比べる
import numpy as np, sympy as sp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def solve(k, A, H, qm, T0, N=3000):
    z = np.linspace(0, H, N + 1); h = z[1]
    M = np.zeros((N + 1, N + 1)); b = np.zeros(N + 1)
    M[0, 0] = 1; b[0] = T0
    for i in range(1, N):
        M[i, i - 1] = 1; M[i, i] = -2; M[i, i + 1] = 1; b[i] = -A * h * h / k
    # 底：ゴースト点で k (T_{N+1}-T_{N-1})/(2h) = q_m
    M[N, N - 1] = 2; M[N, N] = -2; b[N] = -A * h * h / k - 2 * h * qm / k
    T = np.linalg.solve(M, b)
    q = k * np.gradient(T, h)
    return z, T, q
qs, T0, H, A, k = 6.5e-2, 10.0, 3.0e4, 1.0e-6, 2.5
qm = qs - A * H
z, T, q = solve(k, A, H, qm, T0)
print('q(0)', q[0], ' T(H)', T[-1], ' 割合', A * H / q[0])
qm_, A_, H_, z_, T0_, qs_, k_ = sp.symbols('q_m A H z T_0 q_s k')
vals = [{'q_m': 0.035, 'A': 1e-6, 'H': 3e4, 'z': 1.2e4, 'T_0': 10, 'q_s': 0.065, 'k': 2.5},
        {'q_m': 0.02, 'A': 3e-6, 'H': 1e4, 'z': 7e3, 'T_0': -5, 'q_s': 0.05, 'k': 3.1}]
def Tz(s):
    # q_s と q_m の整合：q_m = q_s - A H の組で数値解を作り，深さ z の温度を読む
    zz, TT, _ = solve(s['k'], s['A'], s['H'], s['q_s'] - s['A'] * s['H'], s['T_0'])
    return np.interp(s['z'], zz, TT)
def qz(s):
    zz, TT, qq = solve(s['k'], s['A'], s['H'], s['q_m'], s['T_0'])
    return np.interp(s['z'], zz, qq)
check(__file__, [('1', 'q(z)', qz), ('1', 'q_s', lambda s: solve(s['k'], s['A'], s['H'], s['q_m'], s['T_0'])[2][0]), ('2', 'T(z)', Tz),
                 ('3', '割合', float(f'{A * H / q[0]:.2g}')), ('3', 'T(H)', float(f'{T[-1]:.2g}')), ('4', '温度', T0 + qs * H / k)], vals=vals, tol=2e-4)
