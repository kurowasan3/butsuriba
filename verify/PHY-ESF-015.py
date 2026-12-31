# 輪に通した2つの帯電小球：角 θ1, θ2 の運動方程式（クーロン力の接線成分）を数値積分して解き直す
import numpy as np
from scipy.integrate import solve_ivp

def run(s, phi0, tmax, events=None):
    k, q, a, m1, m2 = s['k'], s['q'], s['a'], s['m_1'], s['m_2']
    def f(t, y):
        t1, t2, w1, w2 = y
        r1 = a*np.array([np.cos(t1), np.sin(t1)]); r2 = a*np.array([np.cos(t2), np.sin(t2)])
        d = r1 - r2; F = k*q*q*d/np.linalg.norm(d)**3          # 1 が受ける力
        e1 = np.array([-np.sin(t1), np.cos(t1)]); e2 = np.array([-np.sin(t2), np.cos(t2)])
        return [w1, w2, F@e1/(m1*a), -F@e2/(m2*a)]
    return solve_ivp(f, [0, tmax], [0, phi0, 0, 0], events=events, rtol=1e-11, atol=1e-13, dense_output=True)

def solve(s):
    k, q, a, m1, m2 = s['k'], s['q'], s['a'], s['m_1'], s['m_2']
    T0 = 2*np.pi*np.sqrt(m1*a**3/(k*q*q))
    # θ2-θ1 = φ。φ=π を通る瞬間
    ev = lambda t, y: (y[1]-y[0]) - np.pi; ev.terminal = True
    r = run(s, np.pi/3, 50*T0, ev); y = r.y_events[0][0]
    v1, v2 = abs(y[2])*a, abs(y[3])*a
    assert abs(m1*v1 - m2*v2) < 1e-8*m1*v1
    # 輪から受ける力：向心方向の運動方程式 N - (クーロン力の外向き成分) = m1 v1^2/a
    t1, t2 = y[0], y[1]
    r1 = a*np.array([np.cos(t1), np.sin(t1)]); r2 = a*np.array([np.cos(t2), np.sin(t2)])
    d = r1 - r2; F = k*q*q*d/np.linalg.norm(d)**3
    N = m1*v1**2/a + F@(r1/a)
    # 往復の範囲：φ の最大値
    full = run(s, np.pi/3, 6*T0); ph = full.y[1]-full.y[0]
    assert abs(ph.max() - 5*np.pi/3) < 1e-4 and abs(ph.min() - np.pi/3) < 1e-6
    # 小さな振動の周期：φ = π+ψ0 から放し、φ が再び最大になる時刻
    def period(fixed2):
        s2 = dict(s, m_2=1e12*m2) if fixed2 else s
        e = lambda t, y: y[3]-y[2]; e.direction = -1                # dφ/dt が + → − に変わる（φ が極大）
        rr = run(s2, np.pi+1e-4, 30*T0, e); ts = rr.t_events[0]
        return (ts[-1]-ts[0])/(len(ts)-1)
    T = period(False); Tf = period(True)
    return dict(v1=v1, v2=v2, N=N, T=T, ratio=T/Tf)

sets = [{'k': 1.0, 'q': 1.0, 'a': 1.0, 'm_1': 1.0, 'm_2': 2.5}, {'k': 2.0, 'q': 0.7, 'a': 1.6, 'm_1': 3.0, 'm_2': 1.2}]
cache = {}
g = lambda key: (lambda s: cache.setdefault(tuple(sorted(s.items())), solve(s))[key])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('2', 'v_1', g('v1')), ('2', 'v_2', g('v2')), ('3', 'N', g('N')), ('4', 'T', g('T')), ('5', 'T/T_0', g('ratio'))],
      vals=sets, tol=2e-5)
