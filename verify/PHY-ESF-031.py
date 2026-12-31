# 分極による引力 -C/r^s の散乱：軌道を数値積分して，小角の曲がりと捕獲の境目 b_c を直接求める
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def run(b, C=1.0, m=1.0, v0=1.0, s=4, X=60.0):
    def rhs(t, y):
        x, yy, vx, vy = y; r = np.hypot(x, yy); f = -s*C/r**(s+2)/m
        return [vx, vy, f*x, f*yy]
    close = lambda t, y: np.hypot(y[0], y[1]) - 1e-2*b; close.terminal = True
    sol = solve_ivp(rhs, (0, 4*X/v0), [-X, b, v0, 0], rtol=1e-10, atol=1e-12, events=close)
    vx, vy = sol.y[2, -1], sol.y[3, -1]
    return sol.status == 1, abs(np.arctan2(vy, vx))
# (1) 大きな b での曲がりの角
C, m, v0 = 1.0, 1.0, 1.0; E = 0.5*m*v0**2
for b in [6.0, 8.0]:
    _, th = run(b)
    assert abs(th - 3*np.pi*C/(4*E*b**4))/th < 0.02
# (2) 捕獲の境目：数値の軌道で二分法
lo, hi = 1.0, 3.0
for _ in range(25):
    mid = (lo + hi)/2
    if run(mid)[0]: lo = mid
    else: hi = mid
bc_num = (lo + hi)/2
assert abs(bc_num - (4*C/E)**0.25) < 2e-3
# (4) s=6 で E を変えたときの b_c の比が (C/E)^{1/s}
def bc_s(s, v):
    lo, hi = 0.3, 5.0
    for _ in range(22):
        mid = (lo + hi)/2
        if run(mid, s=s, v0=v)[0]: lo = mid
        else: hi = mid
    return (lo + hi)/2
r = bc_s(6, 1.0)/bc_s(6, 2.0)
assert abs(r - 4**(1/6)) < 3e-3          # E が4倍 → b_c は 4^{-1/s} 倍
# (5)(ii) s=1 では小さな b でも落ちこまない
assert not run(0.05, s=1)[0]
Cs, Es, bs, ms, ss = sp.symbols('C E b m s', positive=True)
vals = [{Cs: 1.3, Es: 0.7, bs: 2.1, ms: 0.9, ss: 5}, {Cs: 0.4, Es: 2.2, bs: 0.8, ms: 3.1, ss: 3}]
check(__file__, [('1', 'θ', 3*sp.pi*Cs/(4*Es*bs**4)), ('2', 'b_c', (4*Cs/Es)**sp.Rational(1, 4)), ('2', 'σ', sp.pi*(4*Cs/Es)**sp.Rational(1, 2)),
                 ('3', 'σv_0', sp.pi*sp.sqrt(4*Cs/(ms/2))), ('4', 'p', -4/ss), ('4', 's', 4), ('5', 'θ', 3*np.pi/16)], vals=vals, tol=1e-6)
