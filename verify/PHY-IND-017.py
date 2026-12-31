# コイル＋ダイオード＋コンデンサーの昇圧：S を開いた後の L–D–C の閉回路を数値積分（D は i<0 を許さない）して解き直す
import numpy as np
from scipy.integrate import solve_ivp

def transfer(s, v0):
    L, C, E, R0 = s['L'], s['C'], s['E'], s['R_0']
    I0 = E/R0                                     # S を閉じて十分時間後：コイルの電圧 0、電流は R0 だけで決まる
    ev = lambda t, y: y[0]; ev.terminal = True; ev.direction = -1
    r = solve_ivp(lambda t, y: [-y[1]/L, y[0]/C], [0, 10*np.sqrt(L*C)], [I0, v0], events=ev, rtol=1e-12, atol=1e-14)
    return r.t_events[0][0], r.y_events[0][0][1]

def solve(s):
    L, C, E, R0 = s['L'], s['C'], s['E'], s['R_0']
    # (1) 閉じている間：D の b→c 方向の電圧 = V_b - V_c = -(L di/dt) - v ≤ 0 を確かめる
    r = solve_ivp(lambda t, y: [(E - R0*y[0])/L], [0, 30*L/R0], [0], dense_output=True, rtol=1e-12, atol=1e-14)
    ts = np.linspace(0, 30*L/R0, 200); di = (E - R0*r.sol(ts)[0])/L
    assert np.all(-L*di - 0 <= 1e-12)
    I0 = r.y[0, -1]
    t1, V1 = transfer(s, 0.0); t2, V2 = transfer(s, V1)
    V = [0.0]
    for _ in range(12): V.append(transfer(s, V[-1])[1])
    n = next(k for k, v in enumerate(V) if v >= 3*V1*(1-1e-9))
    return dict(I0=I0, t1=t1, V1=V1, V2=V2, t2=t2, V=V, n=n)

sets = [{'L': 0.3, 'C': 0.02, 'E': 1.5, 'R_0': 2.0, 'n': 5}, {'L': 1.7, 'C': 0.4, 'E': 3.0, 'R_0': 0.6, 'n': 7}]
c = {}
def G(k):
    def f(s):
        key = tuple(sorted(s.items()))
        if key not in c: c[key] = solve(s)
        return c[key][k](s) if callable(c[key][k]) else c[key][k]
    return f
for s in sets: c[tuple(sorted(s.items()))] = solve(s); c[tuple(sorted(s.items()))]['Vn'] = (lambda s: c[tuple(sorted(s.items()))]['V'][int(s['n'])])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'I_0', G('I0')), ('2', 't_1', G('t1')), ('2', 'V_1', G('V1')), ('3', 'V_2', G('V2')), ('3', 't_2', G('t2')),
                 ('4', 'V_n', G('Vn')), ('4', '回数', G('n'))], vals=sets, tol=1e-6)
