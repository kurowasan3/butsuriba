# 差動コンデンサー型の加速度センサー：電荷の条件を連立方程式で解き，静電気力は「極板の電位を一定に保ったときのエネルギーの x 微分」（仮想仕事）で別に求める
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
e0, S, d, V, x, phi, k, m, a = sp.symbols('ε_0 S d V x φ k m a', positive=True)
C1 = e0*S/(d - x); C2 = e0*S/(d + x)                    # x：P1 の向きの変位
phis = sp.solve(sp.Eq(C1*(phi - V) + C2*(phi + V), 0), phi)[0]
q1 = sp.simplify(C1*(phis - V)); q2 = sp.simplify(C2*(phis + V))
# 浮いた M：電池につながった極板の電位一定，M の電気量一定 → 力（P1 の向き）= +∂U/∂x
U_float = sp.simplify(C1*(V - phis)**2/2 + C2*(phis + V)**2/2)
F_float = sp.simplify(sp.diff(U_float, x))
assert F_float == 0
# 面の電荷から（Q^2/(2ε0 S) の差）も 0
assert sp.simplify(q1**2 - q2**2) == 0
# 接地した M
U_g = C1*V**2/2 + C2*V**2/2
F_g = sp.diff(U_g, x)
F_lin = sp.series(F_g, x, 0, 2).removeO()
# 数値：静止状態でのつり合いの安定性を運動方程式で確かめる（k - 2ε0 S V^2/d^3 の符号で振動か発散か）
def run(Vv, kk=1.0, mm=1.0, ee=1.0, SS=1.0, dd=1.0):
    Fn = sp.lambdify(x, F_g.subs({e0: ee, S: SS, V: Vv, d: dd}))
    f = lambda t, y: [y[1], (-kk*y[0] + Fn(y[0]))/mm]
    s = solve_ivp(f, (0, 40), [1e-3, 0], rtol=1e-10, atol=1e-13)
    return np.abs(s.y[0]).max()
Vc = np.sqrt(1.0*1.0**3/(2*1.0*1.0))
assert run(0.9*Vc) < 2e-3 and run(1.1*Vc) > 0.1
# 加速度：慣性力とばね
xs = sp.solve(sp.Eq(k*x, m*a), x)[0]
a_phi = sp.solve(sp.Eq(phi, phis.subs(x, xs)), a)[0]
a_num = float(a_phi.subs({k: 1.0, d: 2.0e-6, phi: 4.9e-3, m: 1.0e-9, V: 1.0}))
vals = [{e0: 0.7, S: 1.3, d: 2.1, V: 1.6, x: 0.4, phi: 0.3, k: 2.2, m: 0.9, a: 0.5},
        {e0: 1.9, S: 0.5, d: 1.2, V: 0.8, x: 0.15, phi: 0.6, k: 0.7, m: 1.4, a: 1.1}]
check(__file__, [('1', 'x', xs), ('2', 'C_1', C1), ('2', 'C_2', C2), ('2', 'φ', phis), ('3', 'a', a_phi), ('3', 'aの値', a_num),
                 ('4', 'P_1側の面', q1), ('4', 'P_2側の面', q2), ('5', 'F', F_lin)], vals=vals)
