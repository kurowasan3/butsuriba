# 帯電したしずく：電気的な圧力をエネルギーの微分から，分裂のエネルギーを直接計算
import sympy as sp
Q, a, eps, g, a0 = sp.symbols('Q a epsilon_0 gamma a_0', positive=True)
Ue = Q**2/(8*sp.pi*eps*a)                       # 孤立導体球の静電エネルギー
pe = sp.simplify(-sp.diff(Ue, a)/(4*sp.pi*a**2))  # 電荷一定で膨らむときの外向きの圧力
E = Q/(4*sp.pi*eps*a**2)
assert sp.simplify(pe - eps*E**2/2) == 0
QR = sp.solve(sp.Eq(pe, 2*g/a), Q)[0]
# (3) 数値で根を探す
QRf = sp.Lambda(a, QR)
a1 = sp.nsolve(QRf(sp.Symbol('x'))/QRf(1) - sp.Rational(1, 8), sp.Symbol('x'), 0.3)
ratio = (1/a1)**2
# (4)
ER = sp.simplify(E.subs(Q, QR))
astar = float(4*7.2e-2/(8.9e-12*(3.0e6)**2))
from scipy.optimize import brentq
fE = sp.lambdify(a, ER.subs({g: 7.2e-2, eps: 8.9e-12})/3.0e6 - 1)
astar2 = brentq(fE, 1e-5, 1.0)
assert abs(astar - astar2) < 1e-9
# (5) 分裂
ap = a/2**sp.Rational(1, 3)
U0 = 4*sp.pi*a**2*g + Ue.subs(Q, QR)
U1 = 2*(4*sp.pi*ap**2*g + (QR/2)**2/(8*sp.pi*eps*ap))
dU = sp.simplify(U1 - U0)
rat = sp.simplify((QR/2)/QR.subs(a, ap))
print(QR, a1, astar, dU, rat)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
V = [{Q: 1.3, a: 0.7, eps: 0.9, g: 1.7, a0: 1.9}, {Q: 0.4, a: 2.1, eps: 1.6, g: 0.5, a0: 0.6}]
check(__file__, [('1', 'E', E), ('1', 'p_e', pe), ('2', 'Q_R', QR), ('3', 'a_1', a0*a1), ('3', '倍率', ratio),
                 ('4', 'E_R', ER), ('4', 'a^*', astar), ('5', 'ΔU', dU), ('5', '比', rat)], vals=V, tol=2e-2)
