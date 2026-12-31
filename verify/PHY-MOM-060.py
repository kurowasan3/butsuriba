# 新作（2026-12-31）：軸のまわりに回れる棒に落ちてくっつく粘土
# 角運動量保存で ω を出し，回転の運動方程式を数値積分して1回転の条件を確かめる
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar, brentq
def omega(m, M, l, u, r): return m*u*r/(2*M*l**2 + m*r**2)          # 角運動量 m u r = I ω
def turns(m, M, l, u, r, g=9.8):
    I = 2*M*l**2 + m*r**2; w0 = omega(m, M, l, u, r)
    # 粘土の角度 φ（水平から下向きに測る），重力のトルク m g r cosφ
    f = lambda t, y: [y[1], m*g*r*np.cos(y[0])/I]
    ev = lambda t, y: y[1]; ev.terminal = True
    s = solve_ivp(f, [0, 200], [0, w0], events=ev, rtol=1e-10, atol=1e-12, max_step=0.05)
    return s.y[0, -1] > 2*np.pi or (s.status == 0 and s.y[0, -1] > 1.5*np.pi)
def umin(m, M, l, r, g=9.8): return brentq(lambda u: 0.5*(2*M*l**2+m*r**2)*omega(m, M, l, u, r)**2 - m*g*r, 1e-6, 1e4)
cases = [(0.9, 0.2, 0.5, 3.0, 0.3), (2.0, 0.7, 1.1, 5.0, 0.8)]
for m, M, l, u, r in cases:
    um = umin(m, M, l, r); assert turns(m, M, l, um*1.01, r) and not turns(m, M, l, um*0.99, r)
def ropt(m, M, l, u): return minimize_scalar(lambda r: -omega(m, M, l, u, r), bounds=(1e-6, l), method='bounded', options={'xatol': 1e-12}).x
def ropt2(m, M, l): return minimize_scalar(lambda r: umin(m, M, l, r), bounds=(1e-6, l), method='bounded', options={'xatol': 1e-12}).x
for m, M, l, u, r in cases: assert abs(ropt(m, M, l, u) - ropt2(m, M, l)) < 1e-5
assert abs(ropt(1.0, 0.8, 1.0, 1.0) - 1.0) < 1e-4          # m < 2M なら端が最適
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
P = {c[0]: c for c in cases}
c_ = lambda V: P[min(P, key=lambda q: abs(q-V['m']))]
check(__file__, [('1', 'ω', lambda V: omega(*c_(V))),
  ('2', '割合', lambda V: (lambda m, M, l, u, r: 0.5*(2*M*l**2+m*r**2)*omega(m, M, l, u, r)**2/(0.5*m*u**2))(*c_(V))),
  ('3', 'uの最小値', lambda V: umin(*[c_(V)[i] for i in (0, 1, 2, 4)])),
  ('4', '力積', lambda V: (lambda m, M, l, u, r: m*u - m*r*omega(m, M, l, u, r))(*c_(V))),
  ('5', 'r', lambda V: ropt(*c_(V)[:4])), ('5', 'ωの最大値', lambda V: omega(*c_(V)[:4], ropt(*c_(V)[:4])))],
  vals=[{'m': m, 'M': M, 'l': l, 'u': u, 'r': r, 'g': 9.8} for m, M, l, u, r in cases], tol=1e-6)
