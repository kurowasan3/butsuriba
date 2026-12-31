# 中心に -Q、一様電場 E の中で輪に通した小球：xy 平面の運動を「輪への拘束力」込みで数値積分し、N・周期・速さを求め直す
import numpy as np
from scipy.integrate import solve_ivp

def solve(s):
    k, q, Q, E, m, a = s['k'], s['q'], s['Q'], s['E'], s['m'], s['a']
    def acc_ext(x, y):                      # 輪以外の力
        r = np.hypot(x, y); return np.array([q*E - k*q*Q*x/r**3, -k*q*Q*y/r**3])
    def f(t, Y):                            # 拘束力 N（O 向き）を、円周上に留まる条件 a·r'' = -v^2 から決める
        x, y, vx, vy = Y; F = acc_ext(x, y); n = np.array([x, y])/np.hypot(x, y)
        N = m*(vx*vx+vy*vy)/a + F@n          # O 向きを正：-N n + F の n 成分 = -m v^2/a
        ax, ay = (F - N*n)/m
        return [vx, vy, ax, ay]
    def Nof(Y):
        x, y, vx, vy = Y; n = np.array([x, y])/np.hypot(x, y); return m*(vx*vx+vy*vy)/a + acc_ext(x, y)@n
    T0 = 2*np.pi*np.sqrt(m*a/(q*E))
    # 小振幅の周期
    th = 1e-3; e = lambda t, Y: Y[1]; e.direction = 1
    r = solve_ivp(f, [0, 20*T0], [a*np.cos(th), a*np.sin(th), 0, 0], events=e, rtol=1e-11, atol=1e-13)
    ts = r.t_events[0]; T = (ts[-1]-ts[0])/(len(ts)-1)
    # θ0 = 2π/3 から放し、θ=0（y=0, x>0）を通過する瞬間
    th0 = 2*np.pi/3; e2 = lambda t, Y: Y[1] if Y[0] > 0 else 1.0; e2.terminal = True; e2.direction = -1
    r2 = solve_ivp(f, [0, 20*T0], [a*np.cos(th0), a*np.sin(th0), 0, 0], events=e2, rtol=1e-11, atol=1e-13)
    Y = r2.y_events[0][0]; v = np.hypot(Y[2], Y[3])
    assert abs(np.hypot(Y[0], Y[1]) - a) < 1e-6*a
    vmax = np.max(np.hypot(r2.y[2], r2.y[3])); assert vmax <= v*(1+1e-6)
    # N=0 となる Q：N は Q について 1 次なので 2 点から求める
    s2 = dict(s, Q=2*Q); N1 = Nof(Y)
    x, y, vx, vy = Y; N2 = m*(vx*vx+vy*vy)/a + (q*E - k*q*2*Q/a**2)
    Q0 = Q - N1*(Q)/(N2 - N1)
    # 周期が Q によらないこと
    sQ = dict(s, Q=5*Q)
    return dict(T=T, v=v, N=N1, Q0=Q0)

sets = [{'k': 1.0, 'q': 1.0, 'Q': 0.8, 'E': 1.3, 'm': 0.7, 'a': 1.1}, {'k': 2.0, 'q': 0.6, 'Q': 3.0, 'E': 0.5, 'm': 1.9, 'a': 0.8}]
for s in sets:   # 周期が Q によらない
    assert abs(solve(s)['T']/solve(dict(s, Q=7*s['Q']))['T'] - 1) < 1e-6
cache = {}
g = lambda key: (lambda s: cache.setdefault(tuple(sorted(s.items())), solve(s))[key])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('2', 'T', g('T')), ('3', '速さの最大値', g('v')), ('4', 'N', g('N')), ('4', 'Q_0', g('Q0'))], vals=sets, tol=1e-5)
