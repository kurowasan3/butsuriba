# 陽電子の正面入射：運動方程式を時間で数値積分しながら P=e²a²/(6πε0c³) を足し上げ、放射エネルギーを求め直す
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
e, m, Q, e0, R, v0, c, M = sp.symbols('e m Q epsilon_0 R v_0 c M', positive=True)
r = sp.symbols('r', positive=True)
V = sp.Piecewise((Q/(4*sp.pi*e0*r), r >= R), (Q*(3*R**2 - r**2)/(8*sp.pi*e0*R**3), True))
v1 = sp.sqrt(2*e*V.subs(r, 0)/m)
rmin = sp.solve(sp.Eq(m*v0**2/2, e*Q/(4*sp.pi*e0*r)), r)[0]
v2 = sp.solve(sp.Eq(rmin, R), v0)[0]
vals = {e: 1.0, m: 1.0, Q: 2.0, e0: 1/(4*np.pi), R: 0.5, v0: 1.5, c: 30.0, M: 7.0}
def radiated(mass, speed):
    mu = vals[e]*vals[Q]/(4*np.pi*vals[e0]*mass)
    k = vals[e]**2/(6*np.pi*vals[e0]*vals[c]**3)
    r0 = 4000.0
    f = lambda t, y: [y[1], mu/y[0]**2, k*(mu/y[0]**2)**2]
    ev = lambda t, y: y[0] - r0; ev.terminal = True; ev.direction = 1
    s = solve_ivp(f, [0, 1e7], [r0, -np.sqrt(speed**2 - 2*mu/r0), 0], events=ev, rtol=1e-10, atol=1e-13, method='DOP853')
    tail = 2*k*mu**2/(3*r0**3*speed)   # r0 より遠い部分（v≈v0）の寄与 2∫μ²/r⁴ dr/v0
    return s.y[2, -1] + tail
dE = radiated(vals[m], vals[v0])
K = vals[m]*vals[v0]**2/2
ratio = radiated(vals[M], np.sqrt(2*K/vals[M]))/dE
print('v1 =', v1, ' rmin =', rmin, ' v2 =', v2, ' ΔE(数値) =', dE, ' 陽子/陽電子 =', ratio)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'v_1', v1), ('2', 'r_min', rmin), ('2', 'v_2', v2), ('3', 'ΔE', lambda _: dE), ('4', 1, lambda _: ratio), ('5', '倍', 1/16)],
      vals=vals, tol=2e-4)
