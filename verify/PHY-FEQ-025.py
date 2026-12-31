# PHY-FEQ-025 エアクッションで浮く台：運動量の流れ（すき間から出る空気の運動エネルギーの流れ）と連立方程式で別に解く
import sys, pathlib
import sympy as sp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
W, S, L, rho, Q, dp, v, h = sp.symbols('W S L rho Q dp v h', positive=True)
# 未知数 dp, v, h：台のつり合い・エネルギーの流れ（送風機の仕事率 dp*Q = 出ていく運動エネルギー）・流量
sol = sp.solve([dp * S - W, dp * Q - sp.Rational(1, 2) * rho * (L * h * v) * v**2, Q - L * h * v], [dp, v, h], dict=True)[0]
P = sp.simplify(sol[dp] * Q)
num = {W: 30, S: sp.Rational(1, 8), rho: sp.Rational(6, 5), Q: sp.Rational(1, 50), L: sp.Rational(5, 4)}
print(sol, P, [sp.N(e.subs(num)) for e in (sol[dp], sol[v], sol[h], P)])
# 重さ 4W で同じ h：Q を決め直す
Q2 = sp.solve(sp.Eq(sol[h].subs(W, 4 * W).subs(Q, sp.Symbol('Q2')), sol[h]), sp.Symbol('Q2'))[0]
ratio = sp.simplify((4 * W / S) * Q2 / P)
# (5) 放射状の流れ：p(r) < p0 を数値で
import math
r_in, R, gap, q = 0.01, 0.1, 1e-3, 1e-3
vr = lambda r: q / (2 * math.pi * r * gap)
assert all(0.5 * 1.2 * (vr(R)**2 - vr(r)**2) < 0 for r in (0.02, 0.05, 0.09))
vals = [{'W': 30, 'S': 0.125, 'ρ': 1.2, 'Q': 0.02, 'L': 1.25}, {'W': 7, 'S': 0.3, 'ρ': 1.3, 'Q': 0.05, 'L': 2.1}]
sub = lambda e: (lambda s: float(e.subs({W: s['W'], S: s['S'], rho: s['ρ'], Q: s['Q'], L: s['L']})))
check(__file__, [
    ('1', 'Δp', sub(sol[dp])), ('1', 'Δp の値', sp.N(sol[dp].subs(num))),
    ('2', 'v', sub(sol[v])), ('2', 'v の値', sp.N(sol[v].subs(num))),
    ('3', 'h', sub(sol[h])), ('3', 'h の値', sp.N(sol[h].subs(num))),
    ('4', 'P', sub(P)), ('4', 'P の値', sp.N(P.subs(num))), ('4', '倍率', ratio),
], vals=vals, tol=1e-6)
