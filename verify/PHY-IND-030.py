# PHY-IND-030: 区画Ⅰだけ磁束が変化するはしご形回路．起電力を導線 a に集中させた等価回路で，節点の電位から解き直す
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
beta, R, C = sp.symbols('beta R C', positive=True)

def ladder(e1, e2, Rc=None):
    # 節点：上の導線＝電位 u，下の導線＝0．区画Ⅰの起電力 e1 を a に，区画Ⅱの起電力 e2 は c に（向き：時計回りが正）
    # a：下→上に起電力 e1（時計回りで a は上向き），c：上→下に起電力 -e2 として扱う（時計回りで c は下向き）
    u = sp.Symbol('u')
    Ia_up = (e1 - u)/R                  # a を上向き
    Ib_dn = u/R                         # b を下向き
    Ic_dn = (u + e2)/R if Rc is None else None
    sol = sp.solve(sp.Eq(Ia_up, Ib_dn + Ic_dn), u)[0]
    return [sp.simplify(x.subs(u, sol)) for x in (Ia_up, Ib_dn, Ic_dn)], sol

(Ia, Ib, Ic), u1 = ladder(beta, 0)
(Ja, Jb, Jc), _ = ladder(beta, beta)
print(Ia, Ib, Ic, Ja, Jb)
# (3) コンデンサー：数値積分
Rn, Cn, bn = 2.0, 0.5, 3.0
def rhs(t, y):
    q = y[0]
    # 上の導線の電位 u：a（起電力 bn，上向き）からの電流 = b の電流 + c（コンデンサー）の電流．c の電流 i は u - q/C … 抵抗なし→ u = q/C
    uu = q/Cn
    i = (bn - uu)/Rn - uu/Rn
    return [i]
s = solve_ivp(rhs, [0, 20], [0], dense_output=True, rtol=1e-10, atol=1e-12)
i0 = rhs(0, [0])[0]; qinf = s.y[0, -1]
qq = s.sol(0.7)[0]; tau_num = -0.7/np.log(1 - qq/qinf)
print(i0, qinf, tau_num)
assert abs(i0 - bn/Rn) < 1e-12 and abs(qinf - Cn*bn/2) < 1e-6 and abs(tau_num - Rn*Cn/2) < 1e-5
# (4) 電圧計の読みの和が起電力
Va, Vb = R*Ia, R*Ib
assert sp.simplify(Va + Vb - beta) == 0

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{beta: 3.0, R: 2.0, C: .5}, {beta: .77, R: 13.0, C: 2.3}]
check(__file__, [('1', 'I_a', Ia), ('1', 'I_b', Ib), ('1', 'I_c', Ic), ('2', 'I_b', Jb), ('2', 'I_a', Ja),
                 ('3', 'i_0', beta/R), ('3', 'q_∞', C*beta/2), ('3', 'τ', R*C/2),
                 ('4', '|V_a|', Va), ('4', '|V_b|', Vb)], vals=vals)
print('OK')
