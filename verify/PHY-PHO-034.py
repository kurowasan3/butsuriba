# PHY-PHO-034：熱放射の反動で加速する探査機
import sympy as sp, numpy as np
from scipy.integrate import quad, dblquad
from scipy.optimize import brentq
P, sig, A, e1, e2, c = sp.symbols('P sigma A epsilon_1 epsilon_2 c', positive=True)

# (5)(ii) の 2/3 を，余弦則（単位立体角あたり ∝ cosθ）で立体角について2重積分して確かめる
Wtot = dblquad(lambda th, ph: np.cos(th)*np.sin(th), 0, 2*np.pi, 0, np.pi/2)[0]
Fz = dblquad(lambda th, ph: np.cos(th)**2*np.sin(th), 0, 2*np.pi, 0, np.pi/2)[0]
Fx = dblquad(lambda th, ph: np.cos(th)*np.sin(th)**2*np.cos(ph), 0, 2*np.pi, 0, np.pi/2)[0]
assert abs(Fz/Wtot-2/3) < 1e-9 and abs(Fx) < 1e-9
lam = Fz/Wtot

def Tnum(s):  # 熱のつり合いを数値で解く
    Pv, sv, Av, a1, a2 = (float(s[k]) for k in (P, sig, A, e1, e2))
    return brentq(lambda T: (a1+a2)*sv*Av*T**4-Pv, 1e-6, 1e6)
def Fnum(s):
    T = Tnum(s); Pv, sv, Av, a1, a2, cv = (float(s[k]) for k in (P, sig, A, e1, e2, c))
    return lam*(a2*sv*Av*T**4-a1*sv*Av*T**4)/cv

m_, P_, a_, c_ = 250, 2.0e3, 8.0e-10, 3.0e8
asym = brentq(lambda x: lam*P_*x/c_-m_*a_, 0, 1)
tau = 88*3.16e7
dv = quad(lambda t: a_*2**(-t/tau), 0, 60*tau)[0]
print(f'非対称 {asym:.4f}  Δv={dv:.3f} m/s')

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sets = [{P: 2.3, sig: 0.7, A: 1.4, e1: 0.3, e2: 0.8, c: 3.3}, {P: 0.9, sig: 1.6, A: 0.5, e1: 0.6, e2: 0.9, c: 1.7}]
check(__file__, [('1', 'T', Tnum), ('2', 'F', Fnum)], vals=sets,
      skip={('3', '比'): '下で数値として照合', ('4', 'Δv'): '下で数値として照合'})
check(__file__, [('3', '比', asym), ('4', 'Δv', dv)], vals={}, tol=1e-2,
      skip={('1', 'T'): '上で照合', ('2', 'F'): '上で照合'})
