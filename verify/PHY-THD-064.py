# 水中の泡：温度ごとに (P+2σ/r)(4/3)πr^3=nRT を数値で解き，dr/dT・仕事・熱を数値微分で求める
import numpy as np, sympy as sp
from scipy.optimize import brentq
P, s, r, n, R = sp.symbols('P sigma r n R', positive=True)
def num(sv):
    Pv, sg, rv, nv, Rv = (float(sv[k]) for k in (P, s, r, n, R))
    T0 = (Pv + 2*sg/rv)*4/3*np.pi*rv**3/(nv*Rv)
    rad = lambda T: brentq(lambda x: (Pv + 2*sg/x)*4/3*np.pi*x**3 - nv*Rv*T, 1e-6*rv, 1e3*rv, xtol=1e-15*rv, rtol=1e-15)
    h = 1e-5*T0
    r1, r2 = rad(T0 - h), rad(T0 + h)
    drdT = (r2 - r1)/(2*h)
    # 仕事 ∫p dV を台形で
    rs = np.linspace(r1, r2, 2001); p = Pv + 2*sg/rs; V = 4/3*np.pi*rs**3
    W = np.trapezoid(p, V)
    C = (2.5*nv*Rv*2*h + W)/(nv*2*h)
    dA = 4*np.pi*(r2**2 - r1**2); frac = sg*dA/W
    return drdT, C, frac
vals = [{P: 1.3, s: 0.7, r: 0.9, n: 0.4, R: 1.6}, {P: 0.6, s: 2.1, r: 1.7, n: 1.1, R: 0.8}]
f = lambda i: (lambda sv: num(sv)[i])
d4 = {P: 1.0e5, s: 7.5e-2, r: 1.0e-6, n: 1e-15, R: 8.31}
_, C4, fr4 = num(d4)
big = num({P: 1.0, s: 1e-8, r: 1.0, n: 1.0, R: 1.0})[1]; small = num({P: 1e-8, s: 1.0, r: 1.0, n: 1.0, R: 1.0})[1]
print(C4/8.31, fr4, big, small)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'p', P + 2*s/r), ('2', 'Δr/ΔT', f(0)), ('2', 'C', f(1)), ('3', '割合', f(2))], vals=vals, tol=1e-5,
      skip={('4', 'C'): '下で照合', ('4', '割合'): '下で照合', ('5', '大きい泡の極限'): '下で照合', ('5', '小さい泡の極限'): '下で照合'})
check(__file__, [('4', 'C', C4/8.31), ('4', '割合', fr4), ('5', '大きい泡の極限', big), ('5', '小さい泡の極限', small)], vals={R: 1.0}, tol=1e-5,
      skip={('1', 'p'): '上で照合', ('2', 'Δr/ΔT'): '上で照合', ('2', 'C'): '上で照合', ('3', '割合'): '上で照合'})
