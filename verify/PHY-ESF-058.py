# 誘導双極子：エネルギー U=-(1/2)αE²（α=4πε0 b³）の微分で力を出し、終端速度の運動を数値積分して時間を求め直す
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp, quad
lam, e0, b, r, eta, r0, q = sp.symbols('lambda epsilon_0 b r eta r_0 q', positive=True)
E = lam/(2*sp.pi*e0*r)
U = -sp.Rational(1, 2)*4*sp.pi*e0*b**3*E**2
F = sp.simplify(sp.diff(U, r))          # 導線向きの力の大きさ（= dU/dr > 0）
v = sp.simplify(F/(6*sp.pi*eta*b))
vals = {lam: 1.3, e0: 0.4, b: 0.05, r: 0.8, eta: 0.02, r0: 1.1, q: 0.01}
vf = sp.lambdify(r, v.subs({k_: v_ for k_, v_ in vals.items() if k_ != r}))
ev = lambda t, y: y[0] - 1e-3; ev.terminal = True    # 導線の太さ程度で止める（残りの時間は無視できる）
s = solve_ivp(lambda t, y: [-vf(y[0])], [0, 1e9], [vals[r0]], events=ev, rtol=1e-10, atol=1e-12, method='DOP853')
t0 = s.t_events[0][0]
r1 = sp.solve(sp.Eq(q*E, F), r)[0]
# (5) 交流：力の時間平均（sin² の平均）
avg = quad(lambda t: np.sin(t)**2, 0, 2*np.pi)[0]/(2*np.pi)
print('F =', F, ' v =', v, ' t0(数値) =', t0, ' r1 =', r1, ' 時間の倍率 =', 1/avg)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'F', F), ('2', 'v', v), ('3', 't_0', lambda _: t0), ('4', 'r_1', r1), ('5', '倍', 1/avg)], vals=vals, tol=1e-5)
