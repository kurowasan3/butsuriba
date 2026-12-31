# 回転させて斜面に置いた円柱：滑りの間の運動方程式を数値積分（滑りが止まる瞬間をイベントで検出）し，
# その後の転がりは静止摩擦を含む運動方程式で止まるまで積分して，t1・v1・Q・h を解説とは別に求めて照合する
import numpy as np
from scipy.integrate import solve_ivp
from functools import lru_cache
@lru_cache(None)
def run(m, r, w0, mu, g, th):
    c, s = np.cos(th), np.sin(th)
    fr = mu*m*g*c                                    # 下向きに滑る間の動摩擦力（のぼる向き）
    def f(t, y):
        v, w, x, q = y
        return [fr/m - g*s, -fr*r/(0.5*m*r*r), v, fr*(r*w - v)]
    ev = lambda t, y: r*y[1] - y[0]; ev.terminal = True; ev.direction = -1
    sol = solve_ivp(f, [0, 1e3], [0, w0, 0, 0], events=ev, rtol=1e-12, atol=1e-14)
    t1 = sol.t_events[0][0]; v1, w1, x1, Q = sol.y_events[0][0]
    # 転がり：未知の静止摩擦 F を v=rω の拘束から決めて積分
    F = m*g*s/3; assert F < mu*m*g*c
    def f2(t, y):
        v, x = y
        return [(F - m*g*s)/m, v]
    ev2 = lambda t, y: y[0]; ev2.terminal = True
    s2 = solve_ivp(f2, [0, 1e3], [v1, 0], events=ev2, rtol=1e-12, atol=1e-14)
    x2 = s2.y_events[0][0][1]
    return t1, v1, Q, (x1 + x2)*s
sets = [dict(m=1.3, r=0.2, omega_0=30.0, mu=0.7, g=9.8, theta=0.4), dict(m=0.7, r=0.11, omega_0=55.0, mu=1.4, g=9.8, theta=0.9)]
R = lambda i, mu=None: (lambda s: run(s['m'], s['r'], s['omega_0'], mu or s['mu'], s['g'], s['theta'])[i])
for s in sets: print(run(s['m'], s['r'], s['omega_0'], s['mu'], s['g'], s['theta']), run(s['m'], s['r'], s['omega_0'], 1e6, s['g'], s['theta']))
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [
  ('1', 'a', lambda s: (R(1)(s))/(R(0)(s))),        # 一定加速度：v1/t1
  ('1', 'β', lambda s: (s['omega_0'] - R(1)(s)/s['r'])/R(0)(s)),
  ('2', 't_1', R(0)), ('2', 'v_1', R(1)), ('3', 'Q', R(2)), ('4', 'h', R(3)),
  ('5', 'Q', R(2, 1e6)), ('5', 'h', R(3, 1e6)),
], vals=sets, tol=1e-5)
