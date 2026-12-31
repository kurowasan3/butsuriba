# PHY-MOM-019 検算：壁のばねと動ける山形の台の間を往復する小球
# (a) 1回目の相互作用：山形の曲面を具体的に決めてラグランジュの運動方程式を数値積分
# (b) 相互作用を「運動量・エネルギー保存の連立の解」として直接くり返し，上る回数を数えて境界と比べる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
M, m, g, v0 = sp.symbols('M m g v0', positive=True)
V, h, v, W = sp.symbols('V h v W')
s1 = sp.solve([sp.Eq(m*v0, (M+m)*V), sp.Eq(m*v0**2/2, (M+m)*V**2/2 + m*g*h)], [V, h], dict=True)[0]
s2 = [d for d in sp.solve([sp.Eq(m*v0, m*v + M*W), sp.Eq(m*v0**2, m*v**2 + M*W**2)], [v, W], dict=True) if d[W] != 0][0]

def hump(Mv, mv, gv, vp, VS, Ht=5.0, w=0.8):
    f = lambda s: Ht*np.exp(-s*s/w**2)
    fp = lambda s: -2*s/w**2*f(s)
    fpp = lambda s: (4*s*s/w**4 - 2/w**2)*f(s)
    def rhs(t, y):
        Xq, s, Xd, sd = y
        A = np.array([[Mv+mv, mv], [1.0, 1+fp(s)**2]])
        b = np.array([0.0, -fp(s)*fpp(s)*sd**2 - gv*fp(s)])
        Xdd, sdd = np.linalg.solve(A, b); return [Xd, sd, Xdd, sdd]
    ev = lambda t, y: y[1] + 4*w; ev.terminal = True; ev.direction = -1
    sol = solve_ivp(rhs, [0, 100], [0, -4*w, VS, vp - VS], events=ev, rtol=1e-11, atol=1e-12, max_step=0.005)
    y = sol.y_events[0][0]
    return max(f(s) for s in sol.y[1]), y[2] + y[3], y[2]
vals = {M: 2.9, m: 1.2, g: 9.8, v0: 2.1}
hm, vn, Vn = hump(2.9, 1.2, 9.8, 2.1, 0.0)
print('h1', hm, float(s1[h].subs(vals)), ' v1', vn, float(s2[v].subs(vals)), ' V1', Vn, float(s2[W].subs(vals)))
assert abs(hm/float(s1[h].subs(vals)) - 1) < 1e-4 and abs(vn - float(s2[v].subs(vals))) < 1e-5 and abs(Vn - float(s2[W].subs(vals))) < 1e-5

fv = sp.lambdify((M, m, v0), s2[v]); fW = sp.lambdify((M, m, v0), s2[W])
def ascents(ratio):
    mm, MM = 1.0, ratio
    p, q = 1.0, 0.0                               # P, S の速度（右向き正）
    n = 0
    while p > q + 1e-12:                          # P が S に追いつく
        # 相互作用：S に乗った座標系で静止した S への「衝突」と同じ（運動量・エネルギー保存の解）
        G = (mm*p + MM*q)/(mm + MM)
        u = p - G; Uq = q - G                      # 重心系の速度
        p, q = G - u, G - Uq                       # 重心系で反転（連立の解をそのまま使う）
        n += 1
        if p < 0: p = -p                           # ばねで押し返す
    return n, MM*q*q/(mm*1.0)                      # 回数，S の KE / はじめの P の KE
# 重心系で反転する解が連立方程式の解 s2 と一致することを確認
assert abs(float(sp.simplify(s2[v] - (2*m*v0/(M+m) - v0)).subs(vals))) < 1e-12
for r in np.linspace(1.01, 60, 3000):
    n, frac = ascents(r)
    beta = np.arctan(np.sqrt(1/r))
    assert (2*n-1)*beta < np.pi/2 + 1e-9 and np.pi/2 <= (2*n+1)*beta + 1e-9, (r, n)
    assert frac >= r/(r+1) - 1e-9
assert ascents(3.0)[0] == 1 and ascents(3.0001)[0] == 2 and ascents(5+2*np.sqrt(5) - 1e-6)[0] == 2 and ascents(5+2*np.sqrt(5) + 1e-6)[0] == 3
for r in (1e4, 1e6):
    print('M/m', r, 'n', ascents(r)[0], ' (π/4)√(M/m)', np.pi/4*np.sqrt(r))
    assert abs(ascents(r)[0]/(np.pi/4*np.sqrt(r)) - 1) < 0.02

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_v = [{M: 2.9, m: 1.2, g: 9.8, v0: 2.1}, {M: 7.3, m: 0.4, g: 9.8, v0: 0.9}]
nn = lambda d: np.pi/4*np.sqrt(float(d[M]/d[m]))
check(__file__, [('1', 'h_1', s1[h]), ('1', 'v_1', s2[v]), ('1', 'V_1', s2[W]),
                 ('2', 'r', sp.sqrt(2*(m*v0**2/2))), ('4', '回数', nn), ('4', '倍率の下限', M/(M+m))], vals=_v)
