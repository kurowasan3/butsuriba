# PHY-OPT-072：熱レンズ（差分法で温度分布を解き，光線方程式 x''=(1/n)dn/dx を数値積分して曲がる角を求める）
import numpy as np
from scipy.integrate import solve_ivp


def temp(q, k, h, T0, M=2001):
    """-k T'' = q，T(±h)=T0 を差分法で"""
    x = np.linspace(-h, h, M); dx = x[1] - x[0]
    A = np.zeros((M, M)); b = np.full(M, q * dx * dx / k)
    for i in range(1, M - 1):
        A[i, i - 1], A[i, i], A[i, i + 1] = -1, 2, -1
    A[0, 0] = A[-1, -1] = 1; b[0] = b[-1] = T0
    return x, np.linalg.solve(A, b)


def bend(q, k, h, g, ell, x0, n0=1.33):
    x, T = temp(q, k, h, 0.0, 801)
    n = n0 - g * T; dn = np.gradient(n, x)
    f = lambda z, y: [y[1], np.interp(y[0], x, dn) / np.interp(y[0], x, n)]
    s = solve_ivp(f, [0, ell], [x0, 0.0], rtol=1e-10, atol=1e-14)
    return np.interp(s.y[0, -1], x, n) * s.y[1, -1]  # 出口で空気中へ（屈折の法則：n sin = sin）


# (1) 温度分布
def Tfun(s):
    x, T = temp(s['q'], s['k'], s['h'], s['T_0'])
    return float(np.interp(s['x'], x, T))
# (3)(4) 数値
k, g, ell, h, q = 0.60, 1.0e-4, 5.0e-2, 1.0e-3, 6.0e4
th = bend(q, k, h, g, ell, 1e-4)
f = 1e-4 / th
x, T = temp(q, k, h, 0.0)
dT0 = T[len(T) // 2]
w = 1.0e-3 * (1 + 3.0 / f)
print('f', f, 'dT', dT0, 'width', w)
# (5)(i) h を変えても f は同じ
assert abs(1e-4 / bend(q, k, 2 * h, g, ell, 1e-4) / f - 1) < 1e-3
sig = lambda z, k: float(f'{z:.{k-1}e}')   # 有効数字2桁（光線の x のずれによる 0.3% の差は答えの桁より小さい）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
V = [{'T_0': 3.0, 'q': 2.0, 'k': 1.3, 'h': 0.9, 'x': 0.35, 'γ': 0.01, 'ℓ': 0.5, 'l': 0.5},
     {'T_0': -1.0, 'q': 0.7, 'k': 0.4, 'h': 1.6, 'x': -0.8, 'γ': 0.02, 'ℓ': 0.3, 'l': 0.3}]
th_s = lambda s: bend(s['q'], s['k'], s['h'], s['γ'], s['ℓ'], s['x'] * 1e-3, n0=1.0) / 1e-3   # 細い光線で（x を小さくして線形部分）
check(__file__, [('1', 'T', Tfun), ('2', 'θ', th_s),
                 ('2', '|f|', lambda s: s['x'] * 1e-3 / bend(s['q'], s['k'], s['h'], s['γ'], s['ℓ'], s['x'] * 1e-3, n0=1.0)),
                 ('3', '|f|', sig(f, 2)), ('3', '温度上昇', sig(dT0, 2)), ('4', '幅', sig(w * 1e3, 2))], vals=V, tol=2e-3)
