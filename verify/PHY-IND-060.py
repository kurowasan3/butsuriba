# PHY-IND-060: ソレノイドを取り囲む輪．磁束の式を数値微分・数値積分して最大電流・電気量・仕事を確かめる
import numpy as np, sympy as sp
from scipy.integrate import quad
mu0, n, I0, A, R, T, a, v, Phi0 = sp.symbols('mu_0 n I_0 A R T a v Phi_0', positive=True)
P0, aa, vv, RR = 2.3e-3, 0.07, 0.11, 0.5
Phi = lambda z: P0/2*(1 + z/np.sqrt(z*z + aa*aa))
dPhi = lambda z, h=1e-6: (Phi(z + h) - Phi(z - h))/(2*h)
zs = np.linspace(-1, 1, 200001)
J = vv*dPhi(zs)/RR
assert abs(J.max() - vv*P0/(2*RR*aa)) < 1e-9*J.max()
Qn = quad(lambda z: dPhi(z)/RR, -np.inf, np.inf, limit=400)[0]
assert abs(Qn - P0/RR) < 1e-7*P0/RR
Wn = quad(lambda z: vv/RR*dPhi(z)**2, -np.inf, np.inf, limit=400)[0]
Wf = 3*np.pi*vv*P0**2/(32*RR*aa)
assert abs(Wn/Wf - 1) < 1e-6
# 与えた積分
z = sp.Symbol('z', real=True)
assert sp.simplify(sp.integrate(a**5/(z**2 + a**2)**3, (z, -sp.oo, sp.oo)) - 3*sp.pi/8) == 0

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{mu0: 1.3, n: 2.1, I0: .7, A: .3, R: 1.7, T: 2.2, a: .9, v: .4, Phi0: 1.9}, {mu0: .5, n: 1.1, I0: 2.7, A: 1.3, R: .7, T: .2, a: 1.9, v: 1.4, Phi0: .3}]
check(__file__, [('1', 'Φ_0', mu0*n*I0*A), ('2', 'J', Phi0/(R*T)), ('2', 'H_1', Phi0**2/(R*T)), ('3', '力', 0),
                 ('4', 'J_max', v*Phi0/(2*R*a)), ('4', 'Q', Phi0/R), ('5', 'W', 3*sp.pi*v*Phi0**2/(32*R*a))], vals=vals)
print('OK')
