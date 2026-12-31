# 帯電シャボン玉：電荷 q を少しずつ減らし，各段階で断熱 (p r^5 一定) とつり合いを数値で解いて半径を追う．
# Q は「最後の半径が 2r1/3 になる」条件から数値で決め，ジュール熱は ∫ φ |dq| を台形で積分する
import numpy as np, sympy as sp
from scipy.optimize import brentq
from scipy.integrate import quad
s, r1, e0, Q = sp.symbols('sigma r_1 epsilon_0 Q', positive=True)


def solve(sv):
    sg, R1, E0 = (float(sv[k]) for k in (s, r1, e0))
    K = None
    def final_r(Qv):
        p1 = 4*sg/R1 - Qv**2/(32*np.pi**2*E0*R1**4)
        C = p1*R1**5
        return brentq(lambda r: C/r**5 - 4*sg/r, 1e-6*R1, 10*R1)
    Qmax = np.sqrt(4*sg/R1*32*np.pi**2*E0*R1**4)
    Qv = brentq(lambda q: final_r(q) - 2*R1/3, 1e-9*Qmax, Qmax*(1 - 1e-12))
    p1 = 4*sg/R1 - Qv**2/(32*np.pi**2*E0*R1**4); C = p1*R1**5
    rq = lambda q: brentq(lambda r: C/r**5 + q**2/(32*np.pi**2*E0*r**4) - 4*sg/r, 1e-3*R1, 2*R1)
    joule = quad(lambda q: q/(4*np.pi*E0*rq(q)), 0, Qv, epsabs=0, epsrel=1e-10, limit=200)[0]
    r2 = rq(0.0)
    p2 = C/r2**5
    Tratio = p2*r2**3/(p1*R1**3)
    riso = np.sqrt(p1*R1**3/(4*sg))
    return dict(p1=p1, Q=Qv, T=Tratio, J=joule, riso=riso)


vals = [{s: 0.7, r1: 1.3, e0: 0.4}, {s: 1.9, r1: 0.6, e0: 2.2}]
g = lambda k: (lambda sv: solve(sv)[k])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
p1 = lambda sv: solve(sv)['p1']
check(__file__, [('1', 'p_1', lambda sv: 4*float(sv[s])/float(sv[r1]) - float(sv[Q])**2/(32*np.pi**2*float(sv[e0])*float(sv[r1])**4)),
                 ('2', 'p_1', g('p1')), ('2', 'Q', g('Q')), ('3', 'T_2/T_1', g('T')), ('4', 'ジュール熱', g('J')), ('5', '半径', g('riso'))],
      vals=[{**d, Q: 0.3} for d in vals], tol=1e-6)
