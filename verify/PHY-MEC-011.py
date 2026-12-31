# 倒れる棒：未知数 (G の加速度, 角加速度, N) の連立 1 次方程式を各時刻で解いて θ(t) を数値積分（拘束 y_A=0 を微分した式を使う）
import numpy as np
from scipy.integrate import solve_ivp
from functools import lru_cache
@lru_cache(None)
def run(m, L, g):
    I = m*L*L/12
    def acc(th, w):
        # 未知 [aG, beta, N]： m aG = N - m g ; I beta = N (L/2) sinθ ; aG = -(L/2)(beta sinθ + w^2 cosθ)
        A = np.array([[m, 0, -1], [0, I, -L/2*np.sin(th)], [1, L/2*np.sin(th), 0]])
        b = np.array([-m*g, 0, -L/2*w*w*np.cos(th)])
        return np.linalg.solve(A, b)
    f = lambda t, y: [y[1], acc(y[0], y[1])[1]]
    evs = []
    for target in (np.pi/3, np.pi/2):
        e = (lambda tg: (lambda t, y: y[0] - tg))(target); e.terminal = target == np.pi/2; evs.append(e)
    sol = solve_ivp(f, [0, 100], [1e-6, 0], events=evs, rtol=1e-12, atol=1e-14)
    th60, w60 = sol.y_events[0][0]; th90, w90 = sol.y_events[1][0]
    N60 = acc(th60, w60)[2]; N90 = acc(th90, w90)[2]
    # 任意の角での ω と N（(2)(5) の照合用）
    ts = np.linspace(0.3, 1.4, 5)
    return sol, acc, N60, N90, w90*L/2*np.sin(th90)
def w_at(s):
    sol, acc, *_ = run(s['m'], s['L'], s['g'])
    f = lambda t, y: [y[1], acc(y[0], y[1])[1]]
    e = lambda t, y: y[0] - s['θ']; e.terminal = True
    r = solve_ivp(f, [0, 100], [1e-6, 0], events=e, rtol=1e-12, atol=1e-14)
    th, w = r.y_events[0][0]
    return w, acc(th, w)[2]
sets = [{'m': 1.2, 'L': 0.8, 'g': 9.8, 'θ': 0.7}, {'m': 0.4, 'L': 2.1, 'g': 9.8, 'θ': 1.3}]
for s in sets: print(run(s['m'], s['L'], s['g'])[2:], w_at(s), min(w_at(dict(s, θ=t))[1] for t in np.linspace(0.05, 1.55, 31))/(s['m']*s['g']))
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [
  ('2', 'ω', lambda s: w_at(s)[0]),
  ('3', 'v_G', lambda s: run(s['m'], s['L'], s['g'])[4]),
  ('3', 'N', lambda s: run(s['m'], s['L'], s['g'])[3]),
  ('4', 'N', lambda s: run(s['m'], s['L'], s['g'])[2]),
  ('5', 'N', lambda s: w_at(s)[1]),
], vals=sets, tol=2e-5)
