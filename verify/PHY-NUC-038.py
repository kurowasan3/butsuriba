# リュードベリ原子の電場電離：U(z) の最大を数値で探し，E_n と比べて二分法で電離のしきい電場を求める
import numpy as np, sympy as sp
from scipy.optimize import minimize_scalar, brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

k, e, F, a_0, n = sp.symbols('k e F a_0 n', positive=True)
def peak(kv, ev, Fv):
    r = minimize_scalar(lambda z: kv*ev**2/z + ev*Fv*z, bounds=(1e-6, 1e6), method='bounded', options={'xatol': 1e-12})
    return r.x, -r.fun
kv, ev, Fv, av, nv = 1.3, 0.7, 0.05, 0.4, 3.0
zs, Um = peak(kv, ev, Fv)
assert abs(zs - np.sqrt(kv*ev/Fv)) < 1e-5 and abs(Um + 2*ev*np.sqrt(kv*ev*Fv)) < 1e-8
En = -kv*ev**2/(2*nv**2*av)
Fth = brentq(lambda f: En - peak(kv, ev, f)[1], 1e-8, 10)
assert abs(Fth - kv*ev/(16*av**2*nv**4)) / Fth < 1e-5
# (3) 数値：正確な (20/21)^4 との差は近似の範囲
F20 = 3.2e10/20**4; t20 = F20/1.0e11
dt_exact = t20*(1 - (20/21)**4); dt = (1 - 0.823)*t20
assert abs(dt_exact - dt)/dt < 2e-3
ratio = sp.Rational(1, 16); zr = 4
vals = [{k: 1.3, e: 0.7, F: 0.05, a_0: 0.4, n: 3}, {k: 0.6, e: 1.9, F: 2.3, a_0: 1.7, n: 5}]
check(__file__, [('1', 'z_*', sp.sqrt(k*e/F)), ('1', 'U_max', -2*e*sp.sqrt(k*e*F)), ('2', 'F_n', k*e/(16*a_0**2*n**4)),
                 ('3', 't_20', t20), ('3', 'Δt', dt), ('4', '倍', ratio), ('4', 'z_*/r_n', zr)], vals=vals, tol=2e-2)
