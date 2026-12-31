# PHY-MAG-041 検算：イオンの運動方程式を数値積分して出口の端（傾けた場合も）との交点を求め，出射後の直線と中心の直線の交点までの距離を x→0 に外挿する
import sys, pathlib, math
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

q, m, Vacc, B = 1.3, 0.7, 2.1, 0.9
v = math.sqrt(2*q*Vacc/m)
Phi = math.radians(52.0)
def exit_of(x, eps):
    """入口 (R+x, 0) から +y 向き。磁場 -z（表から裏）。出口の端：E を通り向き (cos(Φ-ε), sin(Φ-ε)) の直線"""
    Rn = m*v/(q*B)
    E = Rn*np.array([math.cos(Phi), math.sin(Phi)]); u = np.array([math.cos(Phi - eps), math.sin(Phi - eps)]); nrm = np.array([-u[1], u[0]])
    f = lambda t, s: [s[2], s[3], q*B/m*(-s[3]), q*B/m*(s[2])]     # a = (q/m) v×(-B ẑ)
    ev = lambda t, s: np.dot(s[:2] - E, nrm); ev.terminal = True; ev.direction = 1
    sol = solve_ivp(f, (0, 10*Rn/v), [Rn + x, 0, 0, v], events=ev, rtol=1e-12, atol=1e-14, max_step=Rn/v/50)
    s = sol.y_events[0][0]
    return s[:2], s[2:]/np.linalg.norm(s[2:]), Rn
R = exit_of(0, 0)[2]
e0, d0, _ = exit_of(0, 0)
assert abs(np.linalg.norm(e0) - R) < 1e-8
def focus(x, eps):
    e1, d1, _ = exit_of(x, eps)
    # e0 + a d0 = e1 + b d1
    A = np.array([d0, -d1]).T; a, b = np.linalg.solve(A, e1 - e0)
    return a, e1, d1
xs = [1e-3*R, 2e-3*R]
ls = [focus(x, 0)[0] for x in xs]; l0 = 2*ls[0] - ls[1]          # 1次の外挿
# (2) ずれと角
x = 1e-4*R
_, e1, d1 = focus(x, 0)
shift = np.dot(e1 - e0, np.array([math.cos(Phi), math.sin(Phi)]))
delta = math.asin(d0[0]*d1[1] - d0[1]*d1[0])
eps = math.radians(17.0)
lps = [focus(x, eps)[0] for x in xs]; lp = 2*lps[0] - lps[1]
# Φ = 60° の値（同じ手順）
Phi = math.radians(60.0); e0, d0, _ = exit_of(0, 0)
l60 = 2*focus(xs[0], 0)[0] - focus(xs[1], 0)[0]
te = math.sqrt(3) - 1
l_te = 2*focus(xs[0], math.atan(te))[0] - focus(xs[1], math.atan(te))[0]
assert abs(l_te/R - 1) < 1e-3
# ε = Φ で平行のまま
_, dpar, _ = exit_of(0.01*R, Phi)
assert abs(dpar[0]*d0[1] - dpar[1]*d0[0]) < 1e-8
Phi = math.radians(52.0)
ms, qs, Vs, Bs, xx, Rs, Ps, es = sp.symbols('m q V B x R Phi epsilon')
check(__file__, [('1', 'R', R), ('2', 'ずれ', shift), ('2', 'δ', delta), ('3', 'l', l0), ('3', 'Φ=60°のl', l60),
                 ('4', "l'", lp), ('4', 'tanε', te)],
      vals={ms: m, qs: q, Vs: Vacc, Bs: B, xx: x, Rs: R, Ps: Phi, es: eps}, tol=2e-3)
