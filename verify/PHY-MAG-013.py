# PHY-MAG-013: サイクロトロン．円運動を数値積分して周期が速さによらないことを確かめ，
# すきまを横切る時刻の列（半周ごと）で電圧の位相を追う離散的なモデルでエネルギーを数え上げる（和を積分にしない）
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar
q, m, B, R, V0, eps = sp.symbols('q m B R V_0 epsilon', positive=True)
qn, mn, Bn = 1.6, 2.0, 0.8
def half_period(v):
    rhs = lambda t, y: [y[2], y[3], qn/mn*y[3]*Bn, -qn/mn*y[2]*Bn]
    ev = lambda t, y: y[1]; ev.direction = -1; ev.terminal = True
    s = solve_ivp(rhs, [1e-9, 10], [0, 0, 0, v], events=ev, rtol=1e-12, atol=1e-14)
    return s.t_events[0][0]
Tc = 2*np.pi*mn/(qn*Bn)
for v in (0.1, 1.0, 7.0):
    assert abs(half_period(v)/(Tc/2) - 1) < 1e-7
# 離散モデル：n 回目に横切る時刻 t_n = t0 + n Tc/2，向きは交互
def energy_history(f, V0n, t0, nmax):
    n = np.arange(nmax); tn = t0 + n*Tc/2
    gain = qn*V0n*np.cos(2*np.pi*f*tn)*(-1.0)**n
    return np.cumsum(gain)
fc = 1/Tc
V0n, Rn = 0.05, 3.0
KR = (qn*Bn*Rn)**2/(2*mn)
K = energy_history(fc, V0n, 0.0, 100000)
Ncross = np.argmax(K >= KR*(1 - 1e-12)) + 1
Nf = float((q*B**2*R**2/(2*m*V0)).subs({q: qn, B: Bn, R: Rn, m: mn, V0: V0n})); assert Ncross - 1 < Nf <= Ncross
# (3)：ε を与えて，はじめの位相を最適化したときの最大エネルギー
def Kmax_num(e):
    f = fc*(1 + e); n = int(3/e)
    best = minimize_scalar(lambda t0: -energy_history(f, V0n, t0, n).max(), bounds=(0, 1/f), method='bounded', options={'xatol': 1e-10})
    return -best.fun
for e in (1e-3, 2e-4):
    ratio = Kmax_num(e)/(2*qn*V0n/(np.pi*e))
    print(e, ratio)
    assert abs(ratio - 1) < 3*e
# 位相のずれ：連続する横切りの位相差（向きの反転を除く）
f = fc*(1 + 1e-3); dphi = (2*np.pi*f*Tc/2) - np.pi
assert abs(dphi/(np.pi*1e-3) - 1) < 1e-9
# (4)：ε_max で K_max = K_R
emax = 4*m*V0/(sp.pi*q*B**2*R**2)
assert sp.simplify((2*q*V0/(sp.pi*eps)).subs(eps, emax) - q**2*B**2*R**2/(2*m)) == 0

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{q: 1.6, m: 2.0, B: .8, R: 3.0, V0: .05, eps: 1e-3}, {q: .37, m: 1.3, B: 2.1, R: .7, V0: 1.9, eps: .02}]
check(__file__, [('1', 'T_c', 2*sp.pi*m/(q*B)), ('1', 'f_c', q*B/(2*sp.pi*m)), ('2', 'K_R', q**2*B**2*R**2/(2*m)),
                 ('2', 'N', q*B**2*R**2/(2*m*V0)), ('2', '時間', q*B**2*R**2/(2*m*V0)*sp.pi*m/(q*B)),
                 ('3', '1回あたりのずれ', sp.pi*eps), ('3', 'K_max', 2*q*V0/(sp.pi*eps)), ('4', 'ε_max', emax)], vals=vals)
print('OK')
