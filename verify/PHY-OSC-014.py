# 水中から浮き上がる円柱：数値積分（解説とは別に運動方程式を直接解く）と SymPy のエネルギー計算で照合
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
rho, S, h, g, a, x = sp.symbols('rho S h g a x', positive=True)
m = sp.Rational(3, 4) * rho * S * h
sub = lambda xx: sp.Min(sp.Max(h - xx, 0), h)          # 水中部分の高さ
F = rho * S * (h - x) * g - m * g                         # 0<x<h の合力
acc_sub = sp.simplify((rho * S * h * g - m * g) / m)      # x<0
x0 = sp.solve(F, x)[0]
w = sp.sqrt(-sp.diff(F, x) / m)
T = 2 * sp.pi / w
# (3) a=3h/8：エネルギー保存 (合力の積分) で v1 と最高点
aa = sp.Rational(3, 8) * h
v1 = sp.sqrt(2 * acc_sub * aa)
xm = [r for r in sp.solve(sp.Eq(m * v1**2 / 2 + sp.integrate(F, (x, 0, x)), 0), x) if r.subs({h: 1}) > 0][0]
# 時間：等加速度部分 + 単振動部分（x = x0 + A sin(w t + φ)）
A = sp.sqrt((0 - x0)**2 + v1**2 / w**2)
t1 = v1 / acc_sub + (sp.pi / 2 - sp.asin((0 - x0) / A)) / w
# (5) 仕事のつり合い：浮力の仕事 = 重力の仕事
H = sp.symbols('H', positive=True)
Wb_in = rho * S * h * g * a + rho * S * g * (h * H - H**2 / 2)
H1 = [r for r in sp.solve(sp.Eq(Wb_in, m * g * (H + a)), H) if r.subs({h: 1, a: sp.Rational(1, 2)}) > 0][0]
H2 = sp.solve(sp.Eq(rho * S * h * g * (a + h / 2), m * g * (H + a)), H)[0]

def sim(av, hv=1.0, gv=9.8):
    def f(t, y):
        sub_h = min(max(hv - y[0], 0.0), hv)
        return [y[1], (sub_h / hv) * 4 / 3 * gv - gv]
    ev = lambda t, y: y[1]; ev.terminal = True; ev.direction = -1
    r = solve_ivp(f, [0, 50], [-av, 0], events=ev, rtol=1e-11, atol=1e-12, max_step=1e-3)
    return r.t_events[0][0], r.y_events[0][0][0]
tt, top = sim(3 / 8)
assert abs(tt - float(t1.subs({h: 1, g: 9.8}))) < 1e-6 and abs(top - 0.75) < 1e-7
for av in (0.3, 0.9, 1.0, 1.4, 2.5):
    _, top = sim(av)
    want = float((H1 if av <= 1 else H2).subs({h: 1, a: av}))
    assert abs(top - want) < 1e-6, (av, top, want)
assert sim(1.001)[1] > 1 and sim(0.999)[1] < 1          # (4) 境目 a=h

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{rho: 1000, S: 0.02, h: 0.4, g: 9.8, x: 0.13, a: 0.25}, {rho: 870, S: 0.005, h: 1.3, g: 9.8, x: 0.7, a: 0.9}]
check(__file__, [('1', '加速度の大きさ', acc_sub), ('2', 'F', F), ('2', 'x_0', x0), ('2', 'T', T),
                 ('3', 'v_1', v1), ('3', 'x_m', xm), ('3', 't_1', t1),
                 ('5', 'a≦h のときの H', H1), ('5', 'a>h のときの H', H2)], vals=vals)
