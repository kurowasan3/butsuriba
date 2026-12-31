# PHY-PHO-028：物質波の閉じこめで支えられる星（中性子星・白色矮星）の半径と限界の質量
import sympy as sp, numpy as np
from scipy.optimize import minimize_scalar, brentq
h, G, mn, M, N, R, c, me = sp.symbols('h G m_n M N R c m_e', positive=True)

def R_eq(hv, Gv, mf, mu, Mv):
    """全エネルギー（非相対論）を数値で最小化して半径を求める"""
    Nv = Mv/mu
    E = lambda lr: Nv*(hv*Nv**(1/3)/np.exp(lr))**2/(2*mf)-0.6*Gv*Mv**2/np.exp(lr)
    g = np.linspace(-40, 40, 8001); i = int(np.argmin([E(x) for x in g]))
    r = minimize_scalar(E, bracket=(g[i-1], g[i], g[i+1]), tol=1e-14)
    return np.exp(r.x)

Rf = lambda s: R_eq(*(float(s[k]) for k in (h, G, mn, mn, M)))
vf = lambda s: float(s[h])*(float(s[M])/float(s[mn]))**(1/3)/(float(s[mn])*Rf(s))
# 相対論の極限：E(R)=(hc N^{4/3} - 3GM^2/5)/R の係数の符号が変わる M を数値で探す
def Mc(hv, cv, Gv, mu):
    return brentq(lambda Mv: hv*cv*(Mv/mu)**(4/3)-0.6*Gv*Mv**2, 1e-6, 1e12)
Mcf = lambda s: Mc(float(s[h]), float(s[c]), float(s[G]), float(s[mn]))
K = N*(h*N**sp.Rational(1, 3)/R)**2/(2*mn)

# (3) 実際の値で比 R/R_w（質量比 1840）
Rn = R_eq(1.0, 1.0, 1.0, 1.0, 7.0); Rw = R_eq(1.0, 1.0, 1/1840, 2.0, 7.0)
ratio = Rn/Rw
# (4) 中性子星／白色矮星の限界の比
r4 = Mc(1.0, 1.0, 1.0, 1.0)/Mc(1.0, 1.0, 1.0, 2.0)
# (5) v=c となる質量が Mc と一致し，GM/(Rc^2) を数値で
for hv, Gv, cv, mf, mu in [(1.0, 1.0, 3.0, 1.0, 1.0), (0.7, 2.0, 5.0, 1/1840, 2.0)]:
    Mv = Mc(hv, cv, Gv, mu)
    Rv = R_eq(hv, Gv, mf, mu, Mv)
    v = hv*(Mv/mu)**(1/3)/(mf*Rv)
    comp = Gv*Mv/(Rv*cv**2)
    print('v/c =', v/cv, ' GM/Rc^2 =', comp)
    if mf == mu: assert abs(v/cv-1) < 1e-6; comp_n = comp
    else: comp_w = comp
print('R/R_w =', ratio, ' Mc 比 =', r4)

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sets = [{h: 1.3, G: 0.7, mn: 0.9, M: 2.4, N: 3.1, R: 1.7, c: 2.2}, {h: 0.6, G: 1.8, mn: 1.6, M: 0.8, N: 1.4, R: 0.5, c: 4.1}]
check(__file__, [('1', '運動エネルギー', K), ('1', 'R', Rf), ('2', 'v', vf), ('4', 'M_c', Mcf)], vals=sets,
      skip={(p, k): '下で数値として照合' for p, k in [('3', '比'), ('4', '倍'), ('5', '中性子星'), ('5', '白色矮星')]})
check(__file__, [('3', '比', ratio), ('4', '倍', r4), ('5', '中性子星', comp_n), ('5', '白色矮星', comp_w)], vals={}, tol=3e-2,
      skip={('1', '運動エネルギー'): '上で照合', ('1', 'R'): '上で照合', ('2', 'v'): '上で照合', ('4', 'M_c'): '上で照合'})
