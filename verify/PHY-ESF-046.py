# 帯電液体中の小球：圧力 p(r) を小球の表面で積分して力を出し、運動方程式を数値積分して時間・距離を求め直す
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
rho, e0, p0, r, V, m, u, v, R, q, r0 = sp.symbols('rho epsilon_0 p_0 r V m u v R q r_0', positive=True)
x = sp.symbols('x')
p = p0 + sp.integrate(rho*rho*x/(2*e0), (x, 0, r))       # dp/dr = ρE
# 小球（半径 b、中心が軸から X）の表面で -p n dA を積分（x 成分）
b, X, th, ph = sp.symbols('b X theta phi', positive=True)
px = X + b*sp.sin(th)*sp.cos(ph); py = b*sp.sin(th)*sp.sin(ph)
pres = p.subs(r, sp.sqrt(px**2 + py**2))
Fx = sp.integrate(sp.integrate(-pres*sp.sin(th)*sp.cos(ph)*b**2*sp.sin(th), (ph, 0, 2*sp.pi)), (th, 0, sp.pi))
F = sp.simplify(-Fx.subs(X, r).subs(b, sp.root(3*V/(4*sp.pi), 3)))    # 内向きを正
K = sp.simplify(F/r)
vals = {rho: 1.3, e0: 0.7, p0: 2.0, r: 0.8, V: 0.5, m: 1.1, u: 0.9, v: 0.4, R: 1.5, q: 0.3, r0: 0.6}
k_ = float(K.subs(vals)); m_ = vals[m]
s = solve_ivp(lambda t, y: [y[1], -k_/m_*y[0]], [0, 20], [vals[r0], 0], events=lambda t, y: y[0], rtol=1e-11, atol=1e-12)
t0 = s.t_events[0][0]
s2 = solve_ivp(lambda t, y: [y[1], -k_/m_*y[0], vals[u]], [0, 20], [0, vals[v], 0], events=lambda t, y: y[0], rtol=1e-11, atol=1e-12, dense_output=True)
tc = [t for t in s2.t_events[0] if t > 1e-6][0]; L = s2.sol(tc)[2]
amp = max(abs(s2.sol(t)[0]) for t in np.linspace(0, tc, 4001))
vcrit = vals[R]*np.sqrt(k_/m_)
print('p =', p, ' F =', F, ' t0 =', t0, ' L =', L, ' 振幅 =', amp, ' v臨界 =', vcrit)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'p(r)', p), ('2', 'F', F), ('3', 't_0', lambda _: t0), ('4', 'L', lambda _: L)], vals=vals, tol=1e-6)
