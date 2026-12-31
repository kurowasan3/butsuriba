# PHY-OSC-086 : ばねにつるした容器への水の出し入れ（運動方程式を区間ごとに数値積分してサイクルを追う）
import numpy as np, sympy as sp, sys, pathlib
from scipy.integrate import solve_ivp
M, m, k, g, n, N = sp.symbols('M m k g n N', positive=True)
def cycles(Mv, mv, kv, gv, ncyc, reverse=False, a0=0.0):
    # y：ばね自然長からの伸び（下向き正）。P0 は Mg/k
    P0 = Mv*gv/kv
    y, v = (P0 + a0 if reverse else P0), 0.0
    full = True   # 次の区間の質量
    t = 0.0; dU = 0.0; t1 = None; d1 = None; h1 = None; ampls = []; tc = []
    for half in range(2*ncyc):
        mass = Mv + (mv if full else 0.0)
        f = lambda tt, s: [s[1], gv - kv*s[0]/mass]
        ev = lambda tt, s: s[1]; ev.terminal = True
        ev.direction = (-1 if ((not reverse and full) or (reverse and not full)) else 1)
        # 下がる区間では速度は正→0（direction -1）
        r = solve_ivp(f, [0, 100], [y, 1e-14*(1 if ev.direction == -1 else -1)], events=ev, rtol=1e-12, atol=1e-14)
        te = r.t_events[0][0]; ye = r.y_events[0][0][0]
        if full:
            dU += mv*gv*(ye - y)   # 水の位置エネルギーの減少（下がれば正）
        if half == 0 and not reverse:
            t1, d1 = te, ye - y
        if half == 1 and not reverse:
            h1 = P0 - ye
        tc.append(te); y = ye; full = not full
        if half % 2 == 1:   # 流し出した直後（空の容器の振幅）
            ampls.append(abs(y - P0))
    return t1, d1, h1, tc[0] + tc[1], ampls, dU
Mv, mv, kv, gv = 2.0, 0.5, 40.0, 9.8
t1, d1, h1, Tc, am, dU = cycles(Mv, mv, kv, gv, 5)
c = mv*gv/kv
print(t1, d1/c, h1/c, [a/c for a in am], dU*kv/(mv*gv)**2)
assert abs(t1 - np.pi*np.sqrt((Mv+mv)/kv)) < 1e-8 and abs(d1 - 2*c) < 1e-9 and abs(h1 - 2*c) < 1e-9
assert np.allclose(np.array(am)/c, [2, 4, 6, 8, 10], atol=1e-7)
assert abs(dU - 2*25*mv**2*gv**2/kv) < 1e-7 and abs(dU - 0.5*kv*am[-1]**2) < 1e-7
# 逆の操作：振幅 2N c から
Nn = 3
_, _, _, _, am2, dU2 = cycles(Mv, mv, kv, gv, Nn, reverse=True, a0=2*Nn*c)
print([a/c for a in am2], dU2)
assert np.allclose(np.array(am2)/c, [4, 2, 0], atol=1e-6) and abs(-dU2 - 2*Nn**2*mv**2*gv**2/kv) < 1e-7
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{M: 2.0, m: 0.5, k: 40.0, g: 9.8, n: 5, N: 3}, {M: 0.7, m: 0.9, k: 13.0, g: 9.8, n: 2, N: 4}]
def num(idx):
    return lambda s: cycles(s[M], s[m], s[k], s[g], int(s[n]))[idx]
check(__file__, [('1', 't_1', num(0)), ('1', 'd_1', num(1)), ('2', 'h_1', num(2)), ('3', 'T_c', num(3)),
                 ('3', 'a_n', lambda s: cycles(s[M], s[m], s[k], s[g], int(s[n]))[4][-1]), ('4', 'ΔU', num(5)),
                 ('5', '回数', lambda s: next(i + 1 for i, a in enumerate(cycles(s[M], s[m], s[k], s[g], int(s[N]), True, 2*s[N]*s[m]*s[g]/s[k])[4]) if a < 1e-6*s[m]*s[g]/s[k])),
                 ('5', "ΔU'", lambda s: -cycles(s[M], s[m], s[k], s[g], int(s[N]), True, 2*s[N]*s[m]*s[g]/s[k])[5])], vals=vals, tol=1e-6)
