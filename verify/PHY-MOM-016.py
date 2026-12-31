# PHY-MOM-016 検算：ばねで打ち出した小球が動ける台の曲面を往復する
# 解説（重心系・換算質量）とは別に，(a) 運動量・エネルギーの連立を SymPy で解き，
# (b) 曲面の形を具体的に決めてラグランジュの運動方程式を数値積分して最高点・床に戻った後の速度を確かめる．
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
M, m, g, k, X, H, v0 = sp.symbols('M m g k X H v0', positive=True)
V, h, u, U = sp.symbols('V h u U')
v0s = sp.solve(sp.Eq(k*X**2/2, m*v0**2/2), v0)[0]
s2 = sp.solve([sp.Eq(m*v0, (M+m)*V), sp.Eq(m*v0**2/2, (M+m)*V**2/2 + m*g*h)], [V, h], dict=True)[0]
Vs, h1 = s2[V].subs(v0, v0s), s2[h].subs(v0, v0s)
Xc = sp.solve(sp.Eq(h1, H), X)[0]                    # h1 = H となる X（境界）
s3 = [d for d in sp.solve([sp.Eq(m*v0, m*u + M*U), sp.Eq(m*v0**2, m*u**2 + M*U**2)], [u, U], dict=True) if sp.simplify(d[U]) != 0][0]
X1 = sp.sqrt(m*s3[u]**2/k).subs(v0, v0s)            # 左向きの速さ |u1| でばねを縮める
X1 = sp.simplify(sp.Abs(-s3[u]) * sp.sqrt(m/k)).subs(v0, v0s)
# 押し返された P の速度 -u1 と Q の速度 U1 の差（相対速度）→ 2回目の高さ
w = -s3[u] - s3[U]
s5 = sp.solve([sp.Eq(m*(-s3[u]) + M*s3[U], (M+m)*V), sp.Eq(m*s3[u]**2/2 + M*s3[U]**2/2, (M+m)*V**2/2 + m*g*h)], [V, h], dict=True)[0]
ratio = sp.simplify(s5[h] / s2[h])
print('ratio', sp.factor(ratio), ' w', sp.factor(w))
# 追いつく条件：w>0 ⇔ M>3m
assert sp.simplify(w - (M-3*m)*v0/(M+m)) == 0

# (b) 数値：曲面 y=f(s)（s は Q に対する P の水平位置），Lagrangian
def run(Mv, mv, gv, v0v, c=0.6):
    f = lambda s: c*s*s if s > 0 else 0.0
    fp = lambda s: 2*c*s if s > 0 else 0.0
    fpp = lambda s: 2*c if s > 0 else 0.0
    def rhs(t, y):
        Xq, s, Xd, sd = y
        A = np.array([[Mv+mv, mv], [1.0, 1+fp(s)**2]])
        b = np.array([0.0, -fp(s)*fpp(s)*sd**2 - gv*fp(s)])
        Xdd, sdd = np.linalg.solve(A, b); return [Xd, sd, Xdd, sdd]
    ev = lambda t, y: y[1] + 1e-9; ev.terminal = True; ev.direction = -1
    sol = solve_ivp(rhs, [0, 50], [0, 1e-9, 0, v0v], events=ev, rtol=1e-11, atol=1e-12, max_step=0.01)
    hmax = max(f(s) for s in sol.y[1])
    Xd, sd = sol.y_events[0][0][2], sol.y_events[0][0][3]
    return hmax, Xd + sd, Xd
vals = {M: 3.7, m: 1.1, g: 9.8, k: 40.0, X: 0.3, H: 2.0}
v0n = float(v0s.subs(vals))
hm, un, Un = run(3.7, 1.1, 9.8, v0n)
print('numeric h', hm, float(h1.subs(vals)), ' u', un, float(s3[u].subs(v0, v0n).subs(vals)), ' U', Un, float(s3[U].subs(v0, v0n).subs(vals)))
assert abs(hm/float(h1.subs(vals)) - 1) < 1e-4
assert abs(un - float(s3[u].subs(v0, v0n).subs(vals))) < 1e-6 and abs(Un - float(s3[U].subs(v0, v0n).subs(vals))) < 1e-6
# 2回目：Q が U1 で動いているところへ P が -u1 で追いつく．Q の座標系に移らず床の座標で積分
def run2(Mv, mv, gv, vp, VQ, c=0.6):
    f = lambda s: c*s*s if s > 0 else 0.0
    fp = lambda s: 2*c*s if s > 0 else 0.0
    fpp = lambda s: 2*c if s > 0 else 0.0
    def rhs(t, y):
        Xq, s, Xd, sd = y
        A = np.array([[Mv+mv, mv], [1.0, 1+fp(s)**2]])
        b = np.array([0.0, -fp(s)*fpp(s)*sd**2 - gv*fp(s)])
        Xdd, sdd = np.linalg.solve(A, b); return [Xd, sd, Xdd, sdd]
    ev = lambda t, y: y[1] + 1e-9; ev.terminal = True; ev.direction = -1
    sol = solve_ivp(rhs, [0, 50], [0, 1e-9, VQ, vp - VQ], events=ev, rtol=1e-11, atol=1e-12, max_step=0.01)
    return max(f(s) for s in sol.y[1])
vals5 = {M: 6.3, m: 1.1, g: 9.8, k: 40.0, X: 0.3, H: 2.0}
v0n = float(v0s.subs(vals5))
h2n = run2(6.3, 1.1, 9.8, float(-s3[u].subs(v0, v0n).subs(vals5)), float(s3[U].subs(v0, v0n).subs(vals5)))
print('h2/h1 numeric', h2n/float(h1.subs(vals5)), float(ratio.subs(vals5)))
assert abs(h2n/float(h1.subs(vals5)) - float(ratio.subs(vals5))) < 1e-4

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_v = [{M: 3.7, m: 1.1, g: 9.8, k: 40.0, X: 0.3, H: 2.0, v0: 1.7}, {M: 7.9, m: 2.3, g: 9.8, k: 13.0, X: 0.71, H: 0.9, v0: 0.6}]
check(__file__, [('1', 'v_0', v0s), ('2', 'V', Vs), ('2', 'h_1', h1), ('3', 'u_1', s3[u]), ('3', 'U_1', s3[U]),
                 ('4', 'X_1', X1), ('5', 'h_2/h_1', ratio)], vals=_v)
print('X の境界', Xc)
assert sp.simplify(Xc - sp.sqrt(2*m*g*H*(M+m)/(k*M))) == 0
