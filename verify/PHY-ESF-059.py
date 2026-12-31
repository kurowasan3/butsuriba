# イオン結晶：有限の鎖のエネルギーを直接（全組の和で）計算して α1・U_N を求め、(3) は u(r) の最小を数値で探して確かめる
import numpy as np, sympy as sp
from scipy.optimize import minimize_scalar
def chain_energy(N):              # k e²/a = 1 の単位
    s = np.where(np.arange(N) % 2 == 0, 1.0, -1.0); x = np.arange(N, dtype=float)
    E = 0.0
    for i in range(N - 1):
        E += np.sum(s[i]*s[i+1:]/(x[i+1:] - x[i]))
    return E
E1, E2 = chain_energy(3000), chain_energy(6000)
per_ion = (E2 - E1)/3000          # 端の効果を差し引いた 1 個あたり
# 1 つのイオン（中央）の位置エネルギー
M = 400001; c = M//2; s = np.where(np.arange(M) % 2 == 0, 1.0, -1.0); d = np.abs(np.arange(M) - c); d[c] = 1
one = np.sum(np.where(np.arange(M) == c, 0, s[c]*s/d))
alpha1 = -one
# (3)
al, ke2, r0, n = 1.75, 1.44, 0.28, 9
B = al*ke2*r0**(n-1)/n
opt = minimize_scalar(lambda r: -al*ke2/r + B/r**n, bounds=(0.1, 1.0), method='bounded', options={'xatol': 1e-12})
Eb = -opt.fun
print('α1 =', alpha1, ' 1個あたり U_N/N =', per_ion, ' r0(数値) =', opt.x, ' Eb =', Eb, ' 最近接/正確 =', 2/alpha1)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
v = {'N': 7.0, 'k': 1.3, 'e': 0.9, 'a': 1.1, 'alpha': 1.6, 'r_0': 0.7, 'n': 5.0}
check(__file__, [('1', 'α_1', alpha1), ('2', 'U_N', lambda s_: per_ion*s_['N']*s_['k']*s_['e']**2/s_['a']),
                 ('3', 'B', lambda s_: s_['alpha']*s_['k']*s_['e']**2*s_['r_0']**(s_['n']-1)/s_['n'] if abs(minimize_scalar(lambda r: -s_['alpha']*s_['k']*s_['e']**2/r + (s_['alpha']*s_['k']*s_['e']**2*s_['r_0']**(s_['n']-1)/s_['n'])/r**s_['n'], bounds=(0.05, 5), method='bounded', options={'xatol': 1e-12}).x - s_['r_0']) < 1e-6 else float('nan')),
                 ('3', 'E_b', lambda s_: -minimize_scalar(lambda r: -s_['alpha']*s_['k']*s_['e']**2/r + (s_['alpha']*s_['k']*s_['e']**2*s_['r_0']**(s_['n']-1)/s_['n'])/r**s_['n'], bounds=(0.05, 5), method='bounded', options={'xatol': 1e-12}).fun),
                 ('4', 'E_b', float(f'{Eb:.2g}')), ('5', '倍', 2/alpha1)],
      vals=v, tol=2e-5)
