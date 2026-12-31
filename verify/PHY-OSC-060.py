# 新作（2026-12-31）：浅い水槽のセイシュ（体積保存＋エネルギー法）
import sympy as sp
x, xp, L, h, b, rho, g, s, sd = sp.symbols('x xp L h b rho g s sd', positive=True)
# (1) x より右の体積の時間変化 = 断面を通る流量
u = sp.integrate(sd*xp, (xp, x, L/2))*b/(b*h)
U = sp.integrate(rho*b*(s*x)*g*(s*x)/2, (x, -L/2, L/2))
K = sp.integrate(rho*b*h*u**2/2, (x, -L/2, L/2))
C = sp.diff(U, s, 2); D = sp.diff(K, sd, 2)
T = sp.simplify(2*sp.pi*sp.sqrt(D/C))
assert sp.simplify(T - 2*sp.pi*L/sp.sqrt(10*g*h)) == 0
# 浅水波の厳密な基本振動 2L/sqrt(gh) とのずれは 1% 未満（モデルの妥当性の確認）
assert abs(float((T/(2*L/sp.sqrt(g*h))).simplify()) - 1) < 0.01
T4 = float(T.subs({L: 0.5, h: 0.025, g: 9.8}))
h2 = sp.nsolve(T.subs({L: 1.0, g: 9.8}) - T4, h, 0.1)
# (5) 有限の深さの分散関係 ω² = g k tanh(kh)（k = π/L）では周期はモデルより長い
import math
for hh in (0.2, 0.5, 2.0):
    Ttrue = 2*math.pi/math.sqrt(9.8*(math.pi/0.5)*math.tanh(math.pi/0.5*hh)); assert Ttrue > float(T.subs({L: 0.5, h: hh, g: 9.8}))
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sdot = sp.Symbol('w', positive=True)
check(__file__, [('1', 'u', u.subs(sd, sdot)), ('2', 'U', U), ('3', 'K', K.subs(sd, sdot)), ('3', 'T', T),
  ('4', 'T', T4), ('4', '水深', h2)],
  vals=[{x: 0.13, L: 0.5, h: 0.03, b: 0.2, rho: 1000, g: 9.8, s: 0.02, sdot: 0.05}, {x: -0.4, L: 1.3, h: 0.07, b: 0.5, rho: 800, g: 9.8, s: 0.01, sdot: 0.11}], tol=5e-3)
