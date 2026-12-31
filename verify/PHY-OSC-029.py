# 円筒の内面の小球：(x, y) の運動方程式を数値積分（面上は拘束、N=0 で離れ、円に戻るまで放物運動）して照合
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m, g, R, v0, ph = sp.symbols('m g R v_0 phi', positive=True)
h = R * (1 + sp.cos(ph))
v2 = v0**2 - 2 * g * h
N = m * v2 / R - m * g * sp.cos(ph)
lo = sp.solve(sp.Eq(N.subs(ph, sp.pi / 2), 0), v0)[0]; hi = sp.solve(sp.Eq(N.subs(ph, 0), 0), v0)[0]
# (3) 離れる角 c=cosφ1 と放物運動で L を通る条件（記号計算）
c, t = sp.symbols('c t', positive=True)
s_ = sp.sqrt(1 - c**2); vv = sp.sqrt(g * R * c)
tx = R * s_ / (vv * c)
Y = R * c + vv * s_ * tx - g * tx**2 / 2
cs = [x for x in sp.solve(sp.Eq(Y, -R), c) if x.is_positive and x < 1][0]
ph1 = sp.acos(cs)
v0s = sp.sqrt(sp.solve(sp.Eq(N.subs(ph, ph1), 0), v0)[0]**2)
tt = tx.subs(c, cs)
vX = -vv.subs(c, cs) * cs; vY = vv.subs(c, cs) * s_.subs(c, cs) - g * tt
tanb = sp.simplify(-vY / -vX)
hgt = vX**2 / (2 * g); frac = sp.simplify(vY**2 / (vX**2 + vY**2))

def sim(gv, Rv, v0v):
    # 面の上：角 θ（最下点から反時計回り）で θ'' = -(g/R) sin θ、N = m(Rθ'^2 + g cos θ)
    f = lambda t, y: [y[1], -gv / Rv * np.sin(y[0])]
    ev = lambda t, y: Rv * y[1]**2 + gv * np.cos(y[0]); ev.terminal = True; ev.direction = -1
    r = solve_ivp(f, [0, 20], [0, v0v / Rv], events=ev, rtol=1e-12, atol=1e-13)
    th, thd = r.y_events[0][0]
    p = np.array([Rv * np.sin(th), -Rv * np.cos(th)]); v = Rv * thd * np.array([np.cos(th), np.sin(th)])
    ts = np.linspace(1e-6, 10, 200001)
    xs = p[0] + v[0] * ts; ys = p[1] + v[1] * ts - gv * ts**2 / 2
    k = np.argmax(xs**2 + ys**2 > Rv**2)                       # 最初に円の外へ出る（円に当たる）時刻
    return th, ts[k], xs[k], ys[k], v[0], v[1] - gv * ts[k]
gv, Rv = 9.8, 0.5
th, tl, xl, yl, vx, vy = sim(gv, Rv, float(v0s.subs({g: gv, R: Rv})))
assert abs((np.pi - th) - float(ph1)) < 1e-8
assert abs(xl) < 1e-3 and abs(yl + Rv) < 1e-3 and abs(tl - float(tt.subs({g: gv, R: Rv}))) < 1e-4
assert abs(-vy / -vx - float(tanb)) < 1e-3
for vt, ok in ((1.001, True), (0.999, False)):                  # (2) 下限：C の高さで止まる／上半分で離れる
    try:
        th2 = sim(gv, Rv, vt * float(lo.subs({g: gv, R: Rv})))[0]; assert ok and th2 > np.pi / 2
    except IndexError:
        assert not ok

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{m: 0.3, g: 9.8, R: 0.7, v0: 4.0, ph: 0.6}, {m: 1.2, g: 9.8, R: 2.1, v0: 9.0, ph: 2.3}]
check(__file__, [('1', 'N', N), ('3', 'φ_1', ph1), ('3', 'v_0', v0s), ('4', '時間', tt), ('4', 'tan(β)', tanb),
                 ('5', '高さ', hgt), ('5', '倍率', frac)], vals=vals)
assert sp.simplify(lo - sp.sqrt(2 * g * R)) == 0 and sp.simplify(hi - sp.sqrt(5 * g * R)) == 0
