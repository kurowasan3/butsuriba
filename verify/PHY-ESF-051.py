# クーロン散乱：運動方程式を数値積分して最接近距離と散乱角を求め、式と比べる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
k, q, Q, m, v0, b, d = sp.symbols('k q Q m v_0 b d', positive=True)
def run(kv, qv, Qv, mv, vv, bv):
    mu = kv*qv*Qv/mv; X0 = -1e5
    vs = np.sqrt(vv**2 - 2*mu/abs(X0)); y0 = bv*vv/vs          # エネルギーと面積速度を無限遠の値に合わせる
    f = lambda t, y: [y[2], y[3], mu*y[0]/(y[0]**2+y[1]**2)**1.5, mu*y[1]/(y[0]**2+y[1]**2)**1.5]
    s = solve_ivp(f, [0, 2*abs(X0)/vv], [X0, y0, vs, 0], rtol=1e-12, atol=1e-10, method='DOP853', dense_output=True)
    rr = np.hypot(s.y[0], s.y[1]); i = int(rr.argmin())
    from scipy.optimize import minimize_scalar
    o = minimize_scalar(lambda t: np.hypot(*s.sol(t)[:2]), bounds=(s.t[max(i-1, 0)], s.t[min(i+1, len(s.t)-1)]), method='bounded', options={'xatol': 1e-12})
    rmin = o.fun
    vx, vy = s.y[2, -1], s.y[3, -1]
    return rmin, np.arctan2(vy, vx)
vals = {k: 1.0, q: 1.0, Q: 2.0, m: 1.0, v0: 1.0, b: 3.0}
D = 2*vals[k]*vals[q]*vals[Q]/(vals[m]*vals[v0]**2)
rmin, th = run(*(vals[s] for s in (k, q, Q, m, v0, b)))
_, th0 = run(vals[k], vals[q], vals[Q], vals[m], vals[v0], 1e-4)   # ほぼ正面
rmin0, _ = run(vals[k], vals[q], vals[Q], vals[m], vals[v0], 1e-4)
# (4) r_min = 2d となる b を数値で探す
bb = brentq(lambda B: run(vals[k], vals[q], vals[Q], vals[m], vals[v0], B)[0] - 2*D, 0.5*D, 5*D, xtol=1e-9)
th4 = run(vals[k], vals[q], vals[Q], vals[m], vals[v0], bb)[1]
# (5) b ≫ d
bl = 400*D; thl = run(vals[k], vals[q], vals[Q], vals[m], vals[v0], bl)[1]
print('正面の最接近/d =', rmin0/D, ' rmin =', rmin, ' θ =', th, ' b(rmin=2d)/d =', bb/D, ' cosθ =', np.cos(th4), ' 遠方 θ·b/d =', thl*bl/D)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vv = {**vals, d: D}
check(__file__, [('2', 'r_min', lambda _: rmin), ('3', 'tan(θ/2)', lambda _: np.tan(th/2)), ('4', 'b', lambda _: bb), ('4', 'cos(θ)', lambda _: np.cos(th4))],
      vals=vv, tol=2e-4, skip={('3', 'Δt'): '面積速度一定の定義式そのもの（Δφ の欄）なので数値積分では比べない', ('5', 'θ'): 'b≫d の極限の式。下の assert で b=400d の数値積分と比べる'})
assert abs(thl*bl/D - 1) < 3e-3
