# PTC を通した充電：電流と温度の微分方程式を数値積分してトリップと最終温度を確かめる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
E, C, v, K, Tc, T0, Ec, R1, R2 = sp.symbols('E C v K T_c T_0 E_c R_1 R_2', positive=True)
H = C*E*v - C*v**2/2
Ecx = sp.sqrt(2*K*(Tc - T0)/C)
# 数値：C=1, K=1, Tc-T0=1 → Ec=√2, E=2Ec, R1=1, R2=7
Cn, Kn, T0n, Tcn, R1n, R2n = 1.0, 1.0, 0.0, 1.0, 1.0, 7.0
Ecn = np.sqrt(2*Kn*(Tcn - T0n)/Cn); En = 2*Ecn
def rhs(t, y):
    q, T = y; R = R1n if T < Tcn else R2n
    i = (En - q/Cn)/R
    return [i, i*i*R/Kn]
ev = lambda t, y: y[1] - Tcn; ev.terminal = False; ev.direction = 1
s = solve_ivp(rhs, [0, 200], [0, T0n], events=ev, max_step=1e-2, rtol=1e-10, atol=1e-12)
vt = s.y_events[0][0][0]/Cn
Tf = s.y[1, -1]
print(vt/Ecn, 2 - np.sqrt(3), Tf, 4*Tcn - 3*T0n)
assert abs(vt/Ecn - (2 - np.sqrt(3))) < 1e-3 and abs(Tf - (4*Tcn - 3*T0n)) < 1e-3
# H がトリップの有無によらない：R2 を変えても総発熱同じ
for r2 in [3.0, 20.0]:
    R2n = r2; s2 = solve_ivp(rhs, [0, 500], [0, T0n], max_step=5e-2, rtol=1e-10, atol=1e-12)
    assert abs(s2.y[1, -1] - Tf) < 1e-3
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
Vs = [{E: 1.3, C: 0.7, v: 0.9, K: 1.7, Tc: 3.1, T0: 1.1, Ec: 0.8, R1: 0.5, R2: 2.6}, {E: 2.6, C: 1.4, v: 0.3, K: 0.6, Tc: 5.0, T0: 2.0, Ec: 1.5, R1: 1.2, R2: 9.0}]
check(__file__, [('1', 'H', H), ('2', 'E_c', Ecx), ('3', 'v_t', vt/Ecn*Ec), ('3', 'I_1', (En - vt)/Ecn*Ec/R1), ('3', 'I_2', (En - vt)/Ecn*Ec/R2),
                 ('4', 'T_f', T0 + (Tf - T0n)/(Tcn - T0n)*(Tc - T0))], vals=Vs, tol=1e-3)
