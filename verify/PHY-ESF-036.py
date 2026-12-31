# 比例計数管：電場を数値積分で電位から作り直し，電子のなだれを1歩ずつ数え，陽イオンの運動を数値積分して信号の時間変化を求める
import numpy as np, sympy as sp
from scipy.integrate import quad, solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

a, b, V, Eth, Vi, e, mu = 25e-6, 1.0e-2, 1800.0, 3.0e6, 26.0, 1.6e-19, 1.5e-4
lnba = 6.0                                    # 問題の近似 log 400 = 6.0（正確には 5.99）
E = lambda r: V/(r*lnba)
assert abs(quad(lambda r: V/(r*np.log(b/a)), a, b)[0] - V) < 1e-6
rth = V/(Eth*lnba)
dV = quad(E, a, rth)[0]
N = round(dV/Vi); M = 2**N
n0 = 5.9e3/26; q = n0*M*e
# (4) 電子と陽イオンが通る電位差の比（数値積分）
eta = quad(E, a, 2*a)[0]/(quad(E, a, 2*a)[0] + quad(E, 2*a, b)[0])
# (5) 陽イオンの運動
sol = solve_ivp(lambda t, r: [mu*E(r[0])], (0, 5e-3), [2*a], events=lambda t, r: r[0] - b, rtol=1e-10, atol=1e-14, dense_output=True)
T = sol.t_events[0][0]
half = lambda t: quad(E, 2*a, sol.sol(t)[0])[0] - 0.5*quad(E, 2*a, b)[0]
from scipy.optimize import brentq
th = brentq(half, 1e-9, T)
print('T', T, ' t1/2', th, ' 比', th/T)
assert abs(T - b**2*lnba/(2*mu*V))/T < 1e-3
VV, aa, bb, rr = sp.symbols('V a b r', positive=True)
vals = [{VV: 2.0, aa: 0.1, bb: 3.0, rr: 0.5}, {VV: 7.0, aa: 0.02, bb: 1.0, rr: 0.3}]
check(__file__, [('1', 'E', VV/(rr*sp.log(bb/aa))), ('2', 'r_th', rth), ('2', 'N', N), ('2', 'M', M),
                 ('3', 'n_0', n0), ('3', 'q', q), ('4', 'η', eta), ('5', 'T', T), ('5', '比', th/T)], vals=vals, tol=4.5e-2)
