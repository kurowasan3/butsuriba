# トムソン模型の 2 電子：ポテンシャルエネルギーの式からつり合いと固有振動（ヘッセ行列の固有値）を求め直す
import sympy as sp
k, e, m, R, Q, r = sp.symbols('k e m R Q r', positive=True)
x1, x2 = sp.symbols('x1 x2', real=True)
# (1) 一様帯電球の内部の電位エネルギーを積分で作り、力を微分で出す
rho_r = Q*r**3/R**3                                       # 半径 r 内の電荷
Efield = k*rho_r/r**2
U1 = sp.integrate(e*Efield, (r, 0, r))                    # 電子（-e）を O から r まで動かす仕事
F1 = sp.simplify(sp.diff(U1, r))                          # 大きさ（O 向き）
# (2)-(4) 2 電子（Q=2e）、x1<0<x2
U = (U1.subs(Q, 2*e).subs(r, x2) + U1.subs(Q, 2*e).subs(r, -x1)) + k*e**2/(x2 - x1)
sol = sp.solve([sp.diff(U, x1), sp.diff(U, x2)], [x1, x2], dict=True)
sol = [s_ for s_ in sol if s_[x2].is_positive][0]
dd = sp.simplify(sol[x2] - sol[x1])
H = sp.hessian(U, (x1, x2)).subs(sol).applyfunc(sp.simplify)
ev = H.eigenvects()
w = {}
for val, mult, vecs in ev:
    v = vecs[0]; kind = 'same' if sp.simplify(v[0] - v[1]) == 0 else 'opp'
    w[kind] = sp.sqrt(sp.simplify(val/m))
U0 = U1.subs(Q, e); w0 = sp.sqrt(sp.diff(U0, r, 2)/m)
print('d =', dd, ' ω1 =', w['same'], ' ω2 =', w['opp'], ' ω0 =', w0)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'F', F1), ('2', 'd', dd), ('3', 'ω_1', w['same']), ('4', 'ω_2', w['opp']), ('4', 'ω_2/ω_1', w['opp']/w['same']),
                 ('5', 'ω_1/ω_0', w['same']/w0)],
      vals=[{k: 1.3, e: 0.8, m: 2.1, R: 1.7, Q: 0.9, r: 0.6}, {k: 0.5, e: 1.9, m: 0.4, R: 0.8, Q: 2.2, r: 0.3}])
