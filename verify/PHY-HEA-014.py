# ひょう：dr/dt = -λT(h)/(ρ L r)，dh/dt = -b√r を時間で数値積分して地上での半径を求め，
# 地上でちょうど融けきる r0 を数値の根として探す。(1)(2) は半径を固定して時間積分した熱から求める
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq
def fall(r0, lam, rho, L, b, Tg, h0):
    T = lambda h: Tg*(1 - h/h0) if h < h0 else 0.0
    def f(t, y):
        r, h = y; r = max(r, 0.0)
        return [-lam*T(h)/(rho*L*max(r, 1e-15)), -b*np.sqrt(r)]
    ground = lambda t, y: y[1]; ground.terminal = True
    gone = lambda t, y: y[0] - 1e-9*r0; gone.terminal = True
    s = solve_ivp(f, [0, 1e7], [r0, h0], events=[ground, gone], rtol=1e-11, atol=1e-16)
    return s.y[0][-1] if len(s.t_events[0]) else 0.0
def fixed(r, lam, rho, L, b, Tg, h0):
    v = b*np.sqrt(r); tt = h0/v
    Q = quad(lambda t: 4*np.pi*lam*r*Tg*(1 - (h0 - v*t)/h0), 0, tt)[0]
    return Q/L
sets = [{'λ': 20.0, 'ρ': 900.0, 'L': 3.3e5, 'b': 100.0, 'T_g': 8.0, 'h_0': 1500.0, 'r': 0.03, 'r_0': 0.02},
        {'λ': 7.0, 'ρ': 917.0, 'L': 3.34e5, 'b': 160.0, 'T_g': 5.0, 'h_0': 900.0, 'r': 0.004, 'r_0': 0.006}]
A = lambda s: (s['λ'], s['ρ'], s['L'], s['b'], s['T_g'], s['h_0'])
for s in sets: print(fall(s['r_0'], *A(s)), fixed(s['r'], *A(s)))
num = (20.0, 1.0, 3.0e8, 1.0e2, 8.0, 1.5e3)          # ρL=3.0e8 を ρ=1, L=3.0e8 として与える
rc = brentq(lambda r0: fall(r0, *num) - 1e-7*r0, 1e-4, 0.1, xtol=1e-14)
f_est = fixed(rc, *num)/(4/3*np.pi*num[1]*rc**3)
print('r_c', rc, 'f_est', f_est)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [
  ('1', 'Δm', lambda s: fixed(s['r'], *A(s))),
  ('2', 'f', lambda s: fixed(s['r'], *A(s))/(4/3*np.pi*s['ρ']*s['r']**3)),
  ('2', '倍', fixed(2*0.01, *num)/(4/3*np.pi*(0.02)**3)/(fixed(0.01, *num)/(4/3*np.pi*(0.01)**3))),
  ('3', 'r_g^(5/2)', lambda s: fall(s['r_0'], *A(s))**2.5),
  ('4', 'r_c', rc), ('5', '割合', f_est),
], vals=sets, tol=2e-5)
