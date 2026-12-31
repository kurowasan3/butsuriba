# 誘電体の板：C(x) から力を数値微分で作り，運動方程式を数値積分して周期と折り返し点を測る
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
e0, er, L, d, V, m, A, x = sp.symbols('epsilon_0 epsilon_r L d V m A x', positive=True)
Cx = e0*L/d*(er*(L - x) + x)
F0 = sp.simplify(V**2/2*sp.Abs(sp.diff(Cx, x)))            # 電圧一定：F = (1/2)V^2 dC/dx
# 数値
p = dict(e0=1.0, er=3.0, L=1.0, d=0.5, V=1.0, m=0.2)
C = lambda xx: p['e0']*p['L']/p['d']*(p['er']*(p['L'] - abs(xx)) + abs(xx))
h = 1e-6
def Fv(xx):   # 電圧一定：F = +(1/2)V^2 dC/dx（x を増やす向き）
    return 0.5*p['V']**2*(C(xx + h) - C(xx - h))/(2*h)
An = 0.4
ev = lambda t, y: y[0]; ev.direction = 0
s = solve_ivp(lambda t, y: [y[1], Fv(y[0])/p['m']], [0, 20], [An, 0], events=ev, max_step=1e-3, rtol=1e-10, atol=1e-12)
tz = s.t_events[0]; Tn = (tz[2] - tz[0]) if len(tz) > 2 else None
Texp = float((8*sp.sqrt(m*A*d/((er - 1)*e0*L*V**2))).subs({m: .2, A: .4, d: .5, er: 3, e0: 1, L: 1, V: 1}))
print(Tn, Texp); assert abs(Tn/Texp - 1) < 1e-3
vz = s.y_events[0][0][1]; Kn = 0.5*p['m']*vz**2
Wn = p['V']**2*(C(0) - C(An))
# 電気量一定
Q = C(0)*p['V']
def Fq(xx): return -(Q**2/(2*C(xx + h)) - Q**2/(2*C(xx - h)))/(2*h)
s2 = solve_ivp(lambda t, y: [y[1], Fq(y[0])/p['m']], [0, 5], [0, abs(vz)], max_step=1e-3, rtol=1e-10, atol=1e-12)
Ap = s2.y[0].max()
xt = 0.3; ratio = Fq(xt)/Fv(xt)
print(Ap, ratio)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
Vs = {e0: 1.0, er: 3.0, L: 1.0, d: 0.5, V: 1.0, m: 0.2, A: 0.4, x: 0.3}
Vs2 = {e0: 0.7, er: 2.2, L: 1.6, d: 0.3, V: 1.9, m: 1.1, A: 0.5, x: 0.9}
# 2組目は記号の答えを sympy で（独立に：エネルギー保存を sympy で解く）
Kexp = sp.Rational(1, 2)*V**2*(Cx.subs(x, 0) - Cx.subs(x, A))
Aprime = sp.Symbol('Ap', positive=True)
Aps = sp.solve(sp.Eq((Cx.subs(x, 0)*V)**2*(1/(2*Cx.subs(x, Aprime)) - 1/(2*Cx.subs(x, 0))), Kexp), Aprime)[0]
assert abs(float(Aps.subs(Vs)) - Ap) < 1e-4 and abs(float(Kexp.subs(Vs)) - Kn) < 1e-4
Fq_s = sp.diff((Cx.subs(x, 0)*V)**2/(2*Cx), x)
check(__file__, [('1', 'C', Cx), ('1', 'F_0', F0), ('2', 'T', 8*sp.sqrt(m*A*d/((er - 1)*e0*L*V**2))), ('3', 'W', V**2*(Cx.subs(x, 0) - Cx.subs(x, A))),
                 ('3', 'K', Kexp), ('4', "A'", Aps), ('5', 'F/F_0', Fq_s/F0)], vals=[Vs, Vs2])
assert abs(float((Fq_s/F0).subs(Vs)) - ratio) < 1e-4 and abs(float((V**2*(Cx.subs(x, 0) - Cx.subs(x, A))).subs(Vs)) - Wn) < 1e-6
