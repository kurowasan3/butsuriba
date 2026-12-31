# ヴァンデグラフ：充電を時間で積分（数値）して t1 を出し，もれがあるときの定常電位を確かめる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
e0, Eb, w, u, a = 8.85e-12, 3.0e6, 0.10, 10.0, 0.20
smax = 2*e0*Eb
I = smax*w*u
C = 4*np.pi*e0*a
Vmax = Eb*a
s = solve_ivp(lambda t, y: [I/C], [0, 1], [0], events=lambda t, y: y[0] - Vmax, max_step=1e-3)
t1 = s.t_events[0][0]
P = I*Vmax
RL = Vmax/I
# もれ R_L：定常電位 = I R_L
s2 = solve_ivp(lambda t, y: [(I - y[0]/RL)/C], [0, 50], [0], rtol=1e-9)
assert abs(s2.y[0, -1]/Vmax - 1) < 1e-3
A, W, U = sp.symbols('a w u', positive=True)
print(smax, I, Vmax, t1, P, RL)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'σ_max', smax), ('2', 'I_max', I), ('3', 'V_max', Vmax), ('3', 't_1', lambda s: t1*(s[A]/a)**2*(w*u)/(s[W]*s[U])),
                 ('3', 't_1の値', t1), ('4', 'P', P), ('4', 'R_L', RL)], vals=[{A: 0.2, W: 0.1, U: 10.0}, {A: 0.7, W: 0.3, U: 2.0}], tol=3e-2)
assert abs(t1 - 2*np.pi*a**2/(w*u)) < 1e-3
