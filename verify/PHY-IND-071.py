# PHY-IND-071: 回転する棒と直線レール．磁束を数値微分し，電磁力のモーメントは棒に沿った力の数値和で出す
import numpy as np, sympy as sp
from scipy.integrate import quad, solve_ivp
B, d, R, w, u, th, N0 = sp.symbols('B d R omega u theta N_0', positive=True)
pB, pd, pR, pw, pu, pN = 0.9, 0.5, 2.0, 3.0, 0.7, 0.05
Phi = lambda t: pB*0.5*pd*(pd*np.tan(t))            # 三角形の面積×B
dPhi = lambda t, h=1e-6: (Phi(t + h) - Phi(t - h))/(2*h)
def torque(I, t, n=20000):   # OQ に沿って IB の力，モーメント = Σ IB r dr
    Lq = pd/np.cos(t); r = (np.arange(n) + .5)/n*Lq
    return np.sum(I*pB*r)*Lq/n
t0 = 0.6
assert abs(pw*dPhi(t0) - float((B*d**2*w/(2*sp.cos(th)**2)).subs({B: pB, d: pd, w: pw, th: t0}))) < 1e-7
# (2) 接点の速さ u：θ' = u cos^2θ / d
om = pu*np.cos(t0)**2/pd; V2 = om*dPhi(t0)
assert abs(V2 - pB*pd*pu/2) < 1e-8
assert abs(torque(V2/pR, t0) - float((B**2*d**3*u/(4*R*sp.cos(th)**2)).subs({B: pB, d: pd, u: pu, R: pR, th: t0}))) < 1e-8
# (3)
Hn = quad(lambda t: (pw*dPhi(t))**2/pR/pw, 0, np.pi/4)[0]
assert abs(Hn - pB**2*pd**4*pw/(3*pR)) < 1e-8
# (4) 力のモーメントのつり合い torque(ω dΦ/dθ / R) = N0 を ω について解いて積分
omega = lambda t: pN/torque(dPhi(t)/pR, t)   # ω=1 のときのモーメントは dΦ/dθ/R の電流から
assert abs(omega(t0) - 4*pR*pN*np.cos(t0)**4/(pB**2*pd**4)) < 1e-6*omega(t0)
t1n = quad(lambda t: 1/omega(t), 0, np.pi/3, limit=50)[0]
assert abs(t1n - np.sqrt(3)*pB**2*pd**4/(2*pR*pN)) < 1e-6*t1n

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{B: .9, d: .5, R: 2, w: 3, u: .7, th: .6, N0: .05}, {B: 1.9, d: 1.5, R: .2, w: .3, u: 2.7, th: 1.1, N0: 1.5}]
check(__file__, [('1', 'Φ', B*d**2*sp.tan(th)/2), ('1', 'V', B*d**2*w/(2*sp.cos(th)**2)), ('2', "V'", B*d*u/2), ('2', 'N', B**2*d**3*u/(4*R*sp.cos(th)**2)),
                 ('3', 'H', B**2*d**4*w/(3*R)), ('4', 'ω', 4*R*N0*sp.cos(th)**4/(B**2*d**4)), ('4', 't_1', sp.sqrt(3)*B**2*d**4/(2*R*N0))], vals=vals)
print('OK')
