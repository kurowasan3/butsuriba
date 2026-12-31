# 湖の氷：成長の式を数値積分して h_∞/2 までの時間を求め，記号の答えと数値の答えに照らす．T_a を2倍にした場合も数値で
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def t_half(lam, Ta, F, rho, L):
    hinf = lam * Ta / F
    ev = lambda t, y: y[0] - hinf / 2; ev.terminal = True
    # h=0 の特異点を避けるため，h が小さい間は h^2 = 2 λ T_a t/(ρL) を使って h0 から始める
    h0 = hinf * 1e-5; t0 = rho * L * h0 ** 2 / (2 * lam * Ta)
    so = solve_ivp(lambda t, y: [(lam * Ta / y[0] - F) / (rho * L)], [t0, 1e12], [h0], events=ev, rtol=1e-11, atol=1e-14)
    return so.t_events[0][0]
num = dict(lam=2.2, Ta=20, F=22, rho=920, L=3.3e5)
t1 = t_half(**num); print('t_1/2 =', t1, 's', t1 / 86400, '日')
t2 = t_half(**{**num, 'Ta': 40}); print('T_a 2倍：', t2 / t1, '倍')
# 1.0 m に達する時間は短くなること
def t_to(h, lam, Ta, F, rho, L):
    ev = lambda t, y: y[0] - h; ev.terminal = True
    h0 = 1e-6; t0 = rho * L * h0 ** 2 / (2 * lam * Ta)
    return solve_ivp(lambda t, y: [(lam * Ta / y[0] - F) / (rho * L)], [t0, 1e12], [h0], events=ev, rtol=1e-11, atol=1e-14).t_events[0][0]
assert t_to(1.0, **{**num, 'Ta': 40}) < t_to(1.0, **num)
lam, Ta, F, rho, L, h = sp.symbols('λ T_a F ρ L h')
vals = [{'λ': 2.2, 'T_a': 20, 'F': 22, 'ρ': 920, 'L': 3.3e5, 'h': 0.7}, {'λ': 1.3, 'T_a': 7, 'F': 3, 'ρ': 500, 'L': 1e5, 'h': 2.2}]
tnum = lambda s: t_half(s['λ'], s['T_a'], s['F'], s['ρ'], s['L'])
check(__file__, [('1', 'dh/dt', (lam * Ta / h - F) / (rho * L)), ('2', 'h_∞', lam * Ta / F), ('3', 't', tnum),
                 ('4', 'h_∞', 2.0), ('4', 't', float(f'{t1:.2g}')), ('5', '倍', t2 / t1)], vals=vals, tol=1e-5)
