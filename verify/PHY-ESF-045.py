# 空洞のある一様帯電球：O の電場は空洞部分の電荷を直接積分して、空洞内の電場・仕事は電場を線積分して求め直す
import sympy as sp
from scipy import integrate
import numpy as np
rho, e0, R, a, d, q, m = sp.symbols('rho epsilon_0 R a d q m', positive=True)
x = sp.symbols('x', real=True)
# 中心軸上の電場（x 成分）：全体の球（中心 0）＋ 密度 -ρ の小球（中心 d）
Ex_line = rho*x/(3*e0) - rho*(x - d)/(3*e0)            # 空洞内の x 軸上（O' の近く）
E1 = sp.simplify(Ex_line)
t1 = sp.sqrt(2*a/(q*E1/m))
# O→O' の線上：x in [0, d-a] は空洞外、[d-a, d] は空洞内
Eout = rho*x/(3*e0) + rho*a**3/(3*e0*(d - x)**2)          # 負電荷の球は自分に向かう電場（+x）をつくる
W = q*(sp.integrate(Eout, (x, 0, d - a)) + sp.integrate(E1, (x, d - a, d)))   # O→O' で電場がする仕事 = O'→O で必要な仕事
W = sp.simplify(W)
# 数値：O の電場を空洞の電荷 (-ρ) の直接積分で
vals = {rho: 1.3, e0: 0.7, R: 5.0, a: 0.6, d: 1.4, q: 0.9, m: 1.7}
A, Dd = vals[a], vals[d]
f = lambda z, y, xx: (-vals[rho])*(0 - xx)/(4*np.pi*vals[e0]*(xx**2 + y**2 + z**2)**1.5)
Ex0, _ = integrate.tplquad(f, Dd - A, Dd + A, lambda xx: -np.sqrt(max(A**2 - (xx - Dd)**2, 0)), lambda xx: np.sqrt(max(A**2 - (xx - Dd)**2, 0)),
                           lambda xx, y: -np.sqrt(max(A**2 - (xx - Dd)**2 - y**2, 0)), lambda xx, y: np.sqrt(max(A**2 - (xx - Dd)**2 - y**2, 0)), epsabs=1e-10)
print('E1 =', E1, ' W =', W, ' E0(数値) =', Ex0)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'E_1', E1), ('2', 't_1', t1), ('3', 'E_0', lambda v: Ex0), ('4', 'W', W)], vals=vals, tol=1e-5)
