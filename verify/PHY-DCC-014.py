# 太陽電池 I=I0(1-V^2/E0^2)：抵抗をつないだ動作点、最大電力、コンデンサーの直接充電（数値計算で解き直す）
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.integrate import solve_ivp

def solve(s):
    E0, I0, C = s['E_0'], s['I_0'], s['C']
    cell = lambda V: I0*(1-V**2/E0**2)
    R = 2*E0/(3*I0)
    V1 = brentq(lambda V: cell(V)-V/R, 0, E0)                     # 動作点：特性と直線 I=V/R の交点
    m = minimize_scalar(lambda V: -V*cell(V), bounds=(0, E0), method='bounded', options={'xatol': 1e-12})
    Vm = m.x; Pmax = Vm*cell(Vm); Ropt = Vm/cell(Vm)
    tau = C*E0/I0
    ev = lambda t, y: y[0]-E0/2; ev.terminal = True
    sol = solve_ivp(lambda t, y: [cell(y[0])/C, y[0]*cell(y[0])], [0, 50*tau], [0, 0], events=ev, rtol=1e-12, atol=1e-14*E0)
    tA = sol.t_events[0][0]; work = sol.y_events[0][0][1]          # 送りこんだエネルギー（∫IV dt）
    assert abs(work - C*(E0/2)**2/2) < 1e-8*C*E0**2                # 静電エネルギーの増加と一致
    ev2 = lambda t, y: y[0]-Vm; ev2.terminal = True
    tB = solve_ivp(lambda t, y: [cell(y[0])/C], [0, 50*tau], [0], events=ev2, rtol=1e-12, atol=1e-14*E0).t_events[0][0]
    late = solve_ivp(lambda t, y: [cell(y[0])/C], [0, 40*tau], [0], rtol=1e-12, atol=1e-14*E0).y[0, -1]
    return dict(V=V1, I=cell(V1), P=V1*cell(V1), Pmax=Pmax, Ropt=Ropt, tA=tA, tB=tB, ratio=(work/tA)/Pmax, Q=C*late)

sets = [{'E_0': 0.6, 'I_0': 2.3, 'C': 0.8}, {'E_0': 1.7, 'I_0': 0.45, 'C': 3.2}]
cache = {}
def g(k):
    return lambda s: cache.setdefault(tuple(sorted(s.items())), solve(s))[k]
for s in sets: print(s, {k: round(v, 6) for k, v in solve(s).items()})

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'V', g('V')), ('1', 'I', g('I')), ('1', '電力', g('P')), ('2', 'P_max', g('Pmax')), ('2', 'R_opt', g('Ropt')),
                 ('3', 't_A', g('tA')), ('4', 't_B', g('tB')), ('4', 'P̄/P_max', g('ratio')), ('5', '電気量', g('Q'))],
      vals=sets, tol=1e-6)
