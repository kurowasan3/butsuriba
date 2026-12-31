# 双円錐：重心の高さを接点の半径とレールの高さから組み立て，最小の位置を数値で探し，
# ラグランジュの運動方程式 m(x)x'' + m'(x)x'^2/2 + M g H'(x) = 0 を小さな振幅で積分して周期を測る
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.integrate import solve_ivp
from functools import lru_cache
def geom(s):
    R, l, b, D = s['R'], s['ℓ'], s['β'], s['D']
    rho = lambda x: R*(1 - x*np.tan(b)/l)
    H = lambda x: x*x/(2*D) + rho(x)
    return rho, H
@lru_cache(None)
def sim(R, l, b, D, g, M):
    s = {'R': R, 'ℓ': l, 'β': b, 'D': D}
    rho, H = geom(s)
    x0 = minimize_scalar(H, bounds=(1e-9, l/np.tan(b)*0.999), method='bounded', options={'xatol': 1e-13}).x
    m = lambda x: M*(1 + 0.3*R*R/rho(x)**2)
    k = R*np.tan(b)/l                                  # dρ/dx = -k
    dm = lambda x: M*0.3*R*R*2*k/rho(x)**3
    dH = lambda x: x/D - k
    f = lambda t, y: [y[1], -(0.5*dm(y[0])*y[1]**2 + M*g*dH(y[0]))/m(y[0])]
    A = 1e-3*x0
    ev = lambda t, y: y[1]; ev.direction = 1
    sol = solve_ivp(f, [0, 40], [x0 + A, 0], events=ev, rtol=1e-10, atol=1e-14)
    te = sol.t_events[0]
    return x0, (te[3] - te[0])/3
sets = [{'R': 0.05, 'ℓ': 0.12, 'β': 0.3, 'D': 0.6, 'g': 9.8, 'M': 0.4, 'v': 0.3, 'ρ': 0.03}, {'R': 0.08, 'ℓ': 0.2, 'β': 0.2, 'D': 1.5, 'g': 9.8, 'M': 1.1, 'v': 0.7, 'ρ': 0.05}]
for s in sets:
    s['ρ_0'] = s['R']*(1 - s['D']*s['R']*np.tan(s['β'])**2/s['ℓ']**2)
    print(sim(s['R'], s['ℓ'], s['β'], s['D'], s['g'], s['M']), s['ρ_0'])
S = lambda s: sim(s['R'], s['ℓ'], s['β'], s['D'], s['g'], s['M'])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
x = 0.07
check(__file__, [
  ('1', 'H', lambda s: geom(s)[1](x)),
  ('2', 'x_0', lambda s: S(s)[0]),
  ('3', 'K', lambda s: 0.5*s['M']*s['v']**2 + 0.5*0.3*s['M']*s['R']**2*(s['v']/s['ρ'])**2),
  ('4', 'T', lambda s: S(s)[1]),
  ('5', '倍', np.sqrt(1 + 0.3*4)),
], vals=[dict(s, x=x, l=s['ℓ']) for s in sets], tol=2e-5)
