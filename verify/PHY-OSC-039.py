# 動ける台の四分円の曲面：台と小物体の2自由度の厳密な運動方程式を数値積分し、Q での垂直抗力・落下点を直接計算して照合
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
M, m, R, g, h = sp.symbols('M m R g h', positive=True)
v, V = sp.symbols('v V')
sol = sp.solve([m * v + M * V, m * v**2 / 2 + M * V**2 / 2 - m * g * R], [v, V], dict=True)
sol = [s_ for s_ in sol if s_[v].subs({M: 1, m: 1, R: 1, g: 1}) > 0][0]
vs, Vs = sol[v], sol[V]
dX = sp.solve([m * sp.Symbol('dx') + M * sp.Symbol('dX'), sp.Symbol('dx') - sp.Symbol('dX') - R], [sp.Symbol('dx'), sp.Symbol('dX')])[sp.Symbol('dX')]
u = vs - Vs
N = m * g + m * u**2 / R
Nf_before = M * g + N
d = u * sp.sqrt(2 * h / g)

def run(Mv, mv, Rv, gv, hv):
    def acc(y):
        X, ps, Xd, psd = y
        A = np.array([[Mv + mv, mv * Rv * np.cos(ps)], [mv * Rv * np.cos(ps), mv * Rv**2]])
        b = np.array([mv * Rv * psd**2 * np.sin(ps), -mv * gv * Rv * np.sin(ps)])
        return np.linalg.solve(A, b)
    f = lambda t, y: [y[2], y[3], *acc(y)]
    ev = lambda t, y: y[1]; ev.terminal = True; ev.direction = 1
    r = solve_ivp(f, [0, 20], [0, -np.pi / 2, 0, 0], events=ev, rtol=1e-12, atol=1e-14)
    X, ps, Xd, psd = r.y_events[0][0]
    Xdd, psdd = acc([X, ps, Xd, psd])
    # 小物体の加速度（床に対して）と O へ向かう単位ベクトル
    ax = Xdd + Rv * (psdd * np.cos(ps) - psd**2 * np.sin(ps)); ay = Rv * (psdd * np.sin(ps) + psd**2 * np.cos(ps))
    n = np.array([-np.sin(ps), np.cos(ps)])
    Nn = mv * np.dot([ax, ay + gv], n)
    vobj = Xd + Rv * psd * np.cos(ps)
    tf = np.sqrt(2 * hv / gv)
    dist = (vobj - Xd) * tf
    return vobj, Xd, X, Nn, Mv * gv + Nn * np.cos(ps), dist
for Mv, mv in ((2.0, 0.7), (0.6, 1.5)):
    Rv, gv, hv = 0.4, 9.8, 0.9
    sv = {M: Mv, m: mv, R: Rv, g: gv, h: hv}
    vo, Vo, Xo, Nn, Nf, dist = run(Mv, mv, Rv, gv, hv)
    for got, want in ((vo, vs), (Vo, Vs), (Xo, dX), (Nn, N), (Nf, Nf_before), (dist, d)):
        assert abs(got - float(want.subs(sv))) < 1e-7 * (1 + abs(got)), (got, want.subs(sv))

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{M: 2.0, m: 0.7, R: 0.4, g: 9.8, h: 0.9}, {M: 0.6, m: 1.5, R: 1.3, g: 9.8, h: 0.2}]
check(__file__, [('1', 'v', vs), ('1', 'V', Vs), ('2', '距離', -dX), ('3', 'N', N), ('4', '直前', Nf_before), ('4', '直後', M * g), ('5', 'd', d)], vals=vals)
