# トムソン模型の分極：q の電場を一様とせず，電子のつり合いを正確に解いてから力を計算し r→大 の主要項と比べる
import sympy as sp, numpy as np
from scipy.optimize import brentq
from scipy.integrate import quad
k, e, R, E0, q, r = sp.symbols('k e R E_0 q r', positive=True)
x = sp.symbols('x', positive=True)
delta = sp.solve(sp.Eq(k*e**2*x/R**3, e*E0), x)[0]
p = e*delta
Eval = float((k*e/R**2).subs({k: 9.0e9, e: 1.6e-19, R: 5.0e-11}))
# (3)(4) 数値：k=e=R=1, q=0.7
def force(rr, qq=0.7):
    # 電子のずれ δ（P 向き）：q の電場は電子の位置で厳密に kq/(r-δ)^2
    f = lambda d: d - qq/(rr - d)**2       # k e^2 d/R^3 = k q e/(r-d)^2
    d = brentq(f, 0, 0.99)
    return qq/(rr - d)**2 - qq/rr**2, d
for rr in [30.0, 60.0]:
    Fn, d = force(rr)
    print(rr, Fn*rr**5/(2*0.7**2))
    assert abs(Fn*rr**5/(2*0.7**2) - 1) < 0.01
rr = 40.0
Wn = -quad(lambda s: force(s)[0], rr, 4000, limit=200)[0]
Uin = force(rr)[1]**2/2
print(Wn*2*rr**4/0.49, Uin*2*rr**4/0.49)
Fexp = 2*k*q**2*R**3/r**5
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
Vs = [{k: 1.3, e: 0.7, R: 0.9, E0: 1.7, q: 1.1, r: 2.2}, {k: 0.6, e: 1.4, R: 2.1, E0: 0.5, q: 0.3, r: 4.0}]
check(__file__, [('1', 'δ', delta), ('1', 'p', p), ('2', 'E_ion', k*e/R**2), ('2', '値', Eval), ('3', 'F', Fexp),
                 ('4', 'W', (Wn*rr**4/0.49)*k*q**2*R**3/r**4), ('4', 'U_in', (Uin*rr**4/0.49)*k*q**2*R**3/r**4)], vals=Vs, tol=1e-2)
