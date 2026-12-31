# 渦電流：殻ごとの起電力と抵抗から，時間と半径の2重の数値積分で損失を求め，Q の最大も数値で探す（値の組ごとに計算）
import numpy as np, sympy as sp
from scipy.integrate import dblquad, quad
from scipy.optimize import minimize_scalar
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

M, N, A, B, Lw, RHO, RW, W, I, R, E = sp.symbols('μ_0 n a b l ρ R_w ω I_0 r ε', positive=True)
def compute(mu0, n, a, b, ell, rho, Rw, w, I0, r0):
    T = 2*np.pi/w
    def shell_power(r, t):
        emf = np.pi*r**2*mu0*n*I0*w*np.cos(w*t)
        return emf**2/(rho*2*np.pi*r/ell)
    P = dblquad(lambda r, t: shell_power(r, t), 0, T, 0, a)[0]/T
    Re = 2*P/I0**2
    j0 = (np.pi*r0**2*mu0*n*I0*w)/(rho*2*np.pi*r0)
    Lc = n*ell*mu0*n*np.pi*b**2
    beta = Re/w**2
    Qf = lambda om: om*Lc/(Rw + beta*om**2)
    res = minimize_scalar(lambda om: -Qf(om), bounds=(1e-3, 100), method='bounded', options={'xatol': 1e-11})
    eps = mu0*quad(lambda r: r*mu0*n*w*I0/(2*rho), 0, a)[0]/(mu0*n*I0)
    return dict(L=Lc, j0=j0, P=P, Re=Re, wm=res.x, Qmax=Qf(res.x), eps=eps, Qe=w*Lc/Re)
sets = []
for p in [(1.3, 2.1, 0.6, 1.4, 2.5, 0.8, 0.35, 0.9, 1.7, 0.4), (0.7, 3.2, 0.9, 1.1, 1.5, 2.3, 1.2, 1.6, 0.6, 0.5)]:
    c = compute(*p)
    sets.append(({M: p[0], N: p[1], A: p[2], B: p[3], Lw: p[4], RHO: p[5], RW: p[6], W: p[7], I: p[8], R: p[9], E: c['eps']}, c))
vals = [s for s, _ in sets]
pick = lambda k: (lambda s: next(c[k] for v, c in sets if v[M] == s[M]))
check(__file__, [('1', 'L', pick('L')), ('1', 'j_0', pick('j0')), ('2', 'P', pick('P')), ('2', 'R_e', pick('Re')),
                 ('3', 'ω_m', pick('wm')), ('3', 'Q_max', pick('Qmax')), ('4', 'ε', pick('eps')), ('5', 'Q_e', pick('Qe'))], vals=vals, tol=1e-5)
