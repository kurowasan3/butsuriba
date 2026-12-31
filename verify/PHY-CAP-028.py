# 折れ線特性の素子＋RC：時間発展を数値積分して飛び移り・しきいを確かめる
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
r1, r2, r3 = 25.0, 125.0, 50.0
def I(V):
    if V <= 0.10: return V/r1
    if V <= 0.50: return 4.0e-3 - (V - 0.10)/r2
    return 0.80e-3 + (V - 0.50)/r3
def roots(E, R):
    f = lambda V: (E - V)/R - I(V)
    xs = np.linspace(0, 1.5, 30001) + 1.2345e-6; fs = [f(x) for x in xs]
    return [brentq(f, xs[i], xs[i+1]) for i in range(len(xs)-1) if fs[i]*fs[i+1] < 0]
R = 200.0
Es = np.round(np.arange(0.40, 1.20, 0.001), 3)
three = [E for E in Es if len(roots(E, R)) == 3]
E2, E1 = min(three), max(three)
print('E2,E1 ~', E2, E1)
# 掃引（準静的：各 E で前の状態から緩和）
C = 1.0e-11
def relax(E, V0, R=R):
    s = solve_ivp(lambda t, y: [((E - y[0])/R - I(y[0]))/C], [0, 2e-7], [V0], rtol=1e-9, atol=1e-12, method='LSODA')
    return s.y[0, -1]
V = 0.0; up = None; trace = []
for E in np.arange(0, 1.2001, 0.002):
    Vn = relax(E, V)
    if up is None and Vn - V > 0.2: up = (E, Vn)
    V = Vn
down = None
for E in np.arange(1.2, -0.0001, -0.002):
    Vn = relax(E, V)
    if down is None and V - Vn > 0.2: down = (E, Vn)
    V = Vn
print('up', up, 'down', down)
Vup = roots(0.9000001, R)[-1]; Vdown = roots(0.6599999, R)[0]
assert abs(up[1] - roots(up[0], R)[-1]) < 1e-3 and abs(down[1] - roots(down[0], R)[0]) < 1e-3
# 中央の点の安定性：数値でずらして確かめる
rs = roots(0.80, R); VL, VM, VH = rs
assert relax(0.80, VM + 1e-4) > VM + 0.1 and relax(0.80, VM - 1e-4) < VM - 0.1
dQ = C*(VM - VL)
assert relax(0.80, VL + 1.01*(VM - VL)) > 0.5 and relax(0.80, VL + 0.99*(VM - VL)) < 0.2
# R=100：どの E でも交点は1つ
assert all(len(roots(E, 100.0)) == 1 for E in np.arange(0.05, 1.2, 0.01))
print(Vup, Vdown, dQ)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'E_1', 0.10 + R*4.0e-3), ('1', 'E_2', 0.50 + R*0.8e-3), ('3', 'V_up', Vup), ('3', 'V_down', Vdown), ('4', 'ΔQ', dQ)], tol=3e-2)
assert abs(E1 - 0.90) < 0.002 and abs(E2 - 0.66) < 0.002
