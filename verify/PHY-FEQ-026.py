# PHY-FEQ-026 棒と板のくさび形のすき間の水：厳密な円の形から出発し，x/a→0 の主要項を SymPy の級数でとる
import sys, pathlib
import sympy as sp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
a, x, t, g, l, m, eps = sp.symbols('a x t gamma l m epsilon', positive=True)
d_exact = a - sp.sqrt(a**2 - x**2)
d = sp.series(d_exact.subs(x, eps * a), eps, 0, 3).removeO().subs(eps, x / a)          # 主要項
dp = 2 * g / d                                    # 半径 d/2 の半円柱面
F = sp.simplify(dp * 2 * x * l)
# 体積：厳密なすき間の高さの積分の主要項
Vex = 2 * l * sp.integrate(sp.series(d_exact.subs(x, t), t, 0, 3).removeO(), (t, 0, x))
# 数値で厳密形との比が x/a→0 で 1 に近づくこと
Fex = lambda xv, av: float((2 * g / d_exact * 2 * x * l).subs({x: xv, a: av, g: 1, l: 1}))
assert abs(Fex(1e-4, 1.0) / float(F.subs({x: 1e-4, a: 1, g: 1, l: 1})) - 1) < 1e-6
num = {g: sp.Rational(72, 1000), a: sp.Rational(1, 1000), l: sp.Rational(5, 100), x: sp.Rational(2, 10000)}
Fn = sp.N(F.subs(num)); ratio = Fn / (0.4e-3 * 9.8); print(d, F, Vex, Fn, ratio)
x2 = sp.solve(sp.Eq(Vex.subs(x, sp.Symbol('y')), Vex / 8), sp.Symbol('y'))[0]
vals = [{'a': 1.0, 'x': 0.2, 'γ': 0.07, 'l': 3.0}, {'a': 2.5, 'x': 0.3, 'γ': 0.05, 'l': 1.7}]
f = lambda e: (lambda s: float(e.subs({a: s['a'], x: s['x'], g: s['γ'], l: s['l']})))
check(__file__, [
    ('1', 'd', f(d)), ('2', 'p_0-p', f(dp)), ('3', 'F', f(F)), ('3', 'F の値', round(float(Fn), 2)), ('3', '重さの何倍か', round(float(ratio))),  # 有効数字2桁に丸めて比べる,
    ('4', 'V', f(Vex)), ('4', '倍率', sp.simplify(F.subs(x, x2) / F)),
], vals=vals, tol=1e-9)
