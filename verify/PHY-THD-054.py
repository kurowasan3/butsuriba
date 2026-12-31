# 空気入り気圧計：未知数 (P0, c) を2つの読みから連立して解き，感度は数値微分，押し下げは根を数値で求める
import sympy as sp
from scipy.optimize import brentq
P0, c = sp.symbols('P0 c', positive=True)
L = 100
sol = sp.solve([sp.Eq((P0 - 70)*(L - 70), c), sp.Eq((P0 - sp.Rational(85*80, 100))*(L - 85), c)], [P0, c], dict=True)[0]
P0v, cv = float(sol[P0]), float(sol[c]); p1 = P0v - 70
# 感度：P0 を ±ε 変えて h を解き直す
hof = lambda P, top=100: brentq(lambda h: (P - h)*(top - h) - cv, 0, min(P, top) - 1e-9)
eps = 1e-4
sens = (hof(P0v + eps) - hof(P0v - eps))/(2*eps)
h3 = hof(P0v, 76)
# (4) 傾けたときの鉛直高さ：いくつかの角度で数値的に確かめる
import math
for cs in (0.95, 0.8, 0.6, 0.3):
    x = brentq(lambda x: (P0v - x*cs)*(L - x) - cv, 0, L - 1e-9)
    assert x*cs < 70
print(P0v, p1, sens, h3)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'P_0', P0v), ('1', 'p_1', p1), ('2', '倍率', sens), ('3', '高さ', h3)], tol=1e-6)
