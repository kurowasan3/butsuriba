# PHY-MAG-005: 加速電圧型の質量分析器．軌道を数値積分して D を求め，(4) は近似を使わずに数値で δV の上限を探す
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
q, m, V, B, m1, m2, dl, vs = sp.symbols('q m V B m_1 m_2 delta v_s', positive=True)

def D_num(qq, mm, VV, BB):
    v0 = np.sqrt(2*qq*VV/mm)
    def rhs(t, y):
        x, yy, vx, vy = y
        return [vx, vy, qq/mm*vy*BB, -qq/mm*vx*BB]      # B は +z（紙面の裏から表）
    ev = lambda t, y: y[1]; ev.terminal = True; ev.direction = -1
    T = 2*np.pi*mm/(qq*BB)
    s = solve_ivp(rhs, [0, T], [0, 0, 0, v0], events=ev, rtol=1e-12, atol=1e-15, first_step=T*1e-6)
    return s.y_events[0][0][0]
Dsym = 2/B*sp.sqrt(2*m*V/q)
for (qq, mm, VV, BB) in [(1.6e-19, 4.65e-26, 2.0e3, 0.3), (2.0, 3.0, 5.0, 0.7)]:
    assert abs(D_num(qq, mm, VV, BB)/float(Dsym.subs({q: qq, m: mm, V: VV, B: BB})) - 1) < 1e-8
# (4)：近似なしで，2種類の範囲が接する δV を求める
u = 1.66054e-27; e = 1.602e-19; Vn = 2.0e3; Bn = 0.5
mN2, mCO = 28.0061*u, 27.9949*u
Dn = lambda mm, VV: 2/Bn*np.sqrt(2*mm*VV/e)
gap = lambda dV: Dn(mN2, Vn - dV) - Dn(mCO, Vn + dV)
dVmax = brentq(gap, 1e-6, 10)
print('δV max (exact) =', dVmax)
assert abs(dVmax/0.40 - 1) < 5e-3
# (5)：速さをそろえた場合
Dp = 2*m*vs/(q*B)
dDp = sp.simplify(Dp.subs(m, m2) - Dp.subs(m, m1))
ratio2 = sp.limit(((Dsym.subs(m, m2) - Dsym.subs(m, m1))/Dsym.subs(m, m1))/((m2 - m1)/m1), m2, m1)
ratio5 = sp.simplify((dDp/Dp.subs(m, m1))/((m2 - m1)/m1))
assert ratio2 == sp.Rational(1, 2) and ratio5 == 1
# (3)：電圧の幅
Vx = sp.Symbol('Vx', positive=True)
w_exact = Dsym.subs(V, V + dl*V) - Dsym.subs(V, V - dl*V)          # δV = dl*V とおく
w_lin = sp.series(w_exact, dl, 0, 2).removeO()

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{q: 1.3, m: 2.1, V: 3.7, B: .9, m1: 2.0, m2: 2.6, dl: .01, vs: 1.4}, {q: .41, m: 7.3, V: 1.9, B: 2.3, m1: .7, m2: 1.9, dl: .003, vs: .23}]
check(__file__, [('1', 'v', sp.sqrt(2*q*V/m)), ('1', 'D', Dsym), ('2', 'ΔD', Dsym.subs(m, m2) - Dsym.subs(m, m1)), ('2', '何倍か', ratio2),
                 ('3', 'w', w_lin), ('4', 'δVの最大値', 0.40), ('5', "ΔD'", dDp), ('5', '何倍か', ratio5/ratio2)], vals=vals)
print('OK')
