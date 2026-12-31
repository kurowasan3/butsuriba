# 帯電した水素の宇宙模型：力を個別に組み立てて y_c・A を出し、(4) は球殻の運動を数値積分して v∞ を求め直す
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
G, e0, mH, e, rho, y, r, yc, H0, rho0, r0 = sp.symbols('G epsilon_0 m_H e rho y r y_c H_0 rho_0 r_0', positive=True)
M = sp.Rational(4, 3)*sp.pi*r**3*rho
Fe = (y*e)*(M/mH*y*e)/(4*sp.pi*e0*r**2); Fg = G*mH*M/r**2
F = sp.simplify(Fe - Fg)
ycs = sp.solve(sp.Eq(Fe, Fg), y)[0]
A = sp.simplify((F/(mH*r)).subs(y, y))      # 加速度 / r
A_yc = sp.simplify(A.subs(e, sp.sqrt(4*sp.pi*e0*G)*mH/yc))
ycv = 8.6e-11*1.67e-27/1.60e-19
# (4) 数値：y=√2 y_c、G=1 単位
Gv, rho0v, H0v, r0v = 1.0, 0.3, 0.7, 1.0
A0 = 4*np.pi*Gv*rho0v/3
s = solve_ivp(lambda t, Y: [Y[1], A0*r0v**3/Y[0]**2], [0, 1e5], [r0v, H0v*r0v], rtol=1e-11, atol=1e-12, method='DOP853')
rend, vend = s.y[0, -1], s.y[1, -1]
vinf = np.sqrt(vend**2 + 2*A0*r0v**3/rend)       # 残りの位置エネルギーの分を加える
print('y_c =', ycs, '≈', ycv, ' A =', A_yc, ' v∞(数値) =', vinf, ' 最後の v/r =', vend/rend)
ratio = (1e-21/ycv)**2
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = {G: Gv, e0: 0.8, mH: 1.3, e: 0.9, rho: 0.5, y: 2.1, r: 1.7, yc: 1.4, H0: H0v, rho0: rho0v, r0: r0v}
check(__file__, [('1', 'F', F), ('1', 'y_c', ycs), ('2', 'y_c', float(f'{ycv:.2g}')), ('3', 'A', A_yc), ('4', 'v_∞', lambda _: vinf), ('5', '比', float(f'{ratio:.2g}'))],
      vals=vals, tol=1e-6)
