# PHY-IND-024: コンデンサー＋ダイオードを入れたコイルが磁場に落下する．小さな抵抗 r を入れた回路方程式を数値積分して確かめる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
m, C, B, l, g, H, h = sp.symbols('m C B l g H h', positive=True)
# 記号：運動量と電荷の関係（解説とは別に，「有効質量」を使わず連立方程式で解く）
v0 = sp.sqrt(2*g*H); v1s, q1 = sp.symbols('v1s q1')
sol = sp.solve([sp.Eq(m*v0 - B*l*q1, m*v1s), sp.Eq(q1, C*B*l*v1s)], [v1s, q1], dict=True)[0]
V1, Q1 = sol[v1s], sol[q1]
W = sp.simplify(m*v0**2/2 - m*V1**2/2 - Q1**2/(2*C))
aa = sp.Symbol('aa'); A = sp.solve(sp.Eq(m*aa, m*g - B*l*(C*B*l*aa)), aa)[0]
I = C*B*l*A
V2 = sp.sqrt(V1**2 + 2*A*h)
Wp = (C*B*l*V2)**2/(2*C)

def sim(par, diode=True, r=1e-4):
    mm, CC, BB, ll, gg, HH, hh = par
    def rhs(t, y):
        yl, v, q, Qj = y                      # 下の辺の高さ（境界=0），下向き速さ v，電荷 q
        emf = BB*ll*v*(int(yl < 0) - int(yl + hh < 0))
        i = (emf - q/CC)/r
        if diode: i = max(i, 0.0)
        F = BB*ll*i*(int(yl < 0) - int(yl + hh < 0))  # 上向きの力
        return [-v, gg - F/mm, i, i*i*r]
    out = {}
    def ev_top(t, y): return y[0] + hh
    ev_top.terminal = True
    s = solve_ivp(rhs, [0, 50], [HH, 0, 0, 0], events=ev_top, max_step=2e-5, rtol=1e-9, atol=1e-12, method='LSODA')
    # 突入直後（充電が終わった直後）：下の辺が境界を過ぎて少し後
    k = np.argmax(s.y[0] < -1e-6*0 - 2e-4)
    out['v1'] = s.y[1, k]; out['q1'] = s.y[2, k]; j = np.argmax(s.y[0] < -0.01); out['W'] = s.y[3, j]
    out['v2'] = s.y[1, -1]; out['q2'] = s.y[2, -1]
    # 全体が入った後をもう少し追う
    s2 = solve_ivp(rhs, [s.t[-1], s.t[-1] + 0.05], s.y[:, -1] - np.array([1e-9, 0, 0, 0]), max_step=1e-5, rtol=1e-9, atol=1e-12, method='LSODA')
    out['q3'] = s2.y[2, -1]; out['Wp'] = s2.y[3, -1] - s2.y[3, 0]; out['acc'] = (s2.y[1, -1] - s2.y[1, 0])/(s2.t[-1] - s2.t[0]); out['v3'] = s2.y[1, -1]
    return out

par = (0.05, 0.02, 0.8, 0.5, 9.8, 0.3, 0.4)
sub = dict(zip((m, C, B, l, g, H, h), par))
o = sim(par)
print(o, float(V1.subs(sub)), float(V2.subs(sub)))
assert abs(o['v1']/float(V1.subs(sub)) - 1) < 3e-3
assert abs(o['q1']/float(Q1.subs(sub)) - 1) < 3e-3
assert abs(o['v2']/float(V2.subs(sub)) - 1) < 3e-3
assert abs(o['acc']/9.8 - 1) < 1e-3 and abs(o['q3'] - o['q2']) < 1e-9   # 全体が入ると自由落下，電荷は保たれる
o2 = sim(par, diode=False)
assert abs(o2['Wp']/float(Wp.subs(sub)) - 1) < 1e-3 and abs(o2['q3']) < 1e-6 and abs(o2['acc']/9.8 - 1) < 1e-3          # 導線にすると放電するが運動は変わらない
# 抵抗を変えても突入の発熱は同じ：エネルギーの差で確かめる
for r in (1e-3, 1e-4):
    oo = sim(par, r=r)
    Wn = oo['W']
    assert abs(Wn/float(W.subs(sub)) - 1) < 1e-2, (r, Wn)

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{m: .05, C: .02, B: .8, l: .5, g: 9.8, H: .3, h: .4}, {m: 1.3, C: .7, B: 1.9, l: .37, g: 9.8, H: 1.1, h: .23}]
check(__file__, [('1', 'v_1', V1), ('1', 'Q_1', Q1), ('1', 'W', W), ('2', 'a', A), ('2', 'I', I),
                 ('3', 'v_2', V2), ('3', 'V_D', B*l*V2), ('4', "W'", Wp)], vals=vals)
print('OK')
