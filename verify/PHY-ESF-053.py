# 正方形の 4 電荷：3 次元の位置エネルギーを和で作り、ヘッセ行列（ばね定数）と数値積分で各答えを求め直す
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
k, Q, q, m, a, z = sp.symbols('k Q q m a z', positive=True)
X, Y, Z = sp.symbols('X Y Z', real=True)
verts = [(sx*a, sy*a, 0) for sx in (1, -1) for sy in (1, -1)]
U = sum(k*Q*q/sp.sqrt((X-vx)**2 + (Y-vy)**2 + (Z-vz)**2) for vx, vy, vz in verts)
Fz = sp.simplify(-sp.diff(U, Z).subs({X: 0, Y: 0, Z: z}))
umin = sp.sqrt(2*U.subs({X: 0, Y: 0, Z: 0})/m)
Hs = sp.hessian(U, (X, Y, Z)).subs({X: 0, Y: 0, Z: 0}).applyfunc(sp.simplify)
gam = sp.sqrt(-Hs[2, 2]/m); Kx = Hs[0, 0]; om = sp.sqrt(Kx/m)
vals = {k: 1.2, Q: 0.8, q: 0.6, m: 0.9, a: 1.1, z: 0.7}
# (5) -q の粒子を (0,0,√2 a) から放す：数値積分で O の速さ
Uf = sp.lambdify(Z, (-U).subs({X: 0, Y: 0}).subs(vals)); dU = sp.lambdify(Z, sp.diff(-U, Z).subs({X: 0, Y: 0}).subs(vals))
ev = lambda t, y: y[0]; ev.terminal = True
s = solve_ivp(lambda t, y: [y[1], -dU(y[0])/vals[m]], [0, 100], [np.sqrt(2)*vals[a], 0], events=ev, rtol=1e-11, atol=1e-12)
v5 = abs(s.y_events[0][0][1])
print('Fz =', Fz, ' umin =', sp.simplify(umin), ' H =', Hs, ' 和 =', sp.simplify(Hs.trace()), ' v5 =', v5)
assert sp.simplify(Hs.trace()) == 0 and sp.simplify(Hs[0, 0] - Hs[1, 1]) == 0
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
gv = float(gam.subs(vals))
check(__file__, [('1', 'F_z', Fz), ('2', 'u_min', umin), ('3', 'γ', gam), ('4', 'K_x', Kx), ('4', 'ω', om), ('5', 'v', lambda _: v5)],
      vals={**vals, 'gamma': gv}, tol=1e-6)
