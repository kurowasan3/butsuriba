# PHY-IND-055: 電磁カタパルト．定電圧の運動方程式を数値積分して時間・電気量・効率を出し，定電流はエネルギーの和で別に計算する
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
m, B, l, E, R, D, v1, I0, u = sp.symbols('m B l E R D v_1 I_0 u', positive=True)
p = dict(m=0.4, B=0.7, l=0.3, E=6.0, R=0.9, D=1.1)
def rhs(t, y):
    x, v, q, W, H = y
    i = (p['E'] - p['B']*p['l']*v)/p['R']
    return [v, p['B']*i*p['l']/p['m'], i, p['E']*i, i*i*p['R']]
ev = lambda t, y: y[0] - p['D']; ev.terminal = True
s = solve_ivp(rhs, [0, 100], [0, 0, 0, 0, 0], events=ev, rtol=1e-11, atol=1e-13)
t1n = s.t_events[0][0]; x, vv, q, W, H = s.y_events[0][0]
sub = {m: p['m'], B: p['B'], l: p['l'], E: p['E'], R: p['R'], D: p['D'], v1: vv}
t1 = (m*R*v1 + B**2*l**2*D)/(B*l*E)
assert abs(float(t1.subs(sub)) - t1n) < 1e-8
assert abs(q - float((m*v1/(B*l)).subs(sub))) < 1e-9 and abs(W - float((m*E*v1/(B*l)).subs(sub))) < 1e-8
eta = 0.5*p['m']*vv**2/W
assert abs(eta - float((B*l*v1/(2*E)).subs(sub))) < 1e-9 and eta < 0.5
# 定電流：時間刻みで発熱を足す
pI = 2.0; a = p['B']*pI*p['l']/p['m']; T = np.sqrt(2*p['D']/a); un = a*T
Hn = pI**2*p['R']*T; Kn = 0.5*p['m']*un**2
etap = B**2*l**2*D/(B**2*l**2*D + m*R*u)
assert abs(float(etap.subs({**sub, u: un})) - Kn/(Kn + Hn)) < 1e-12
assert abs(un - float(sp.sqrt(2*B*I0*l*D/m).subs({**sub, I0: pI}))) < 1e-12

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
v = sp.Symbol('v', positive=True)
vals = [{m: .4, B: .7, l: .3, E: 6, R: .9, D: 1.1, v: 2.3, v1: 3.1, I0: 2, u: 1.7}, {m: 1.3, B: .37, l: 1.9, E: .71, R: 3.3, D: .6, v: .8, v1: .5, I0: .4, u: 2.9}]
check(__file__, [('1', 'a_0', B*l*E/(m*R)), ('1', 'v_∞', E/(B*l)), ('2', 'q', m*v/(B*l)), ('2', 'W', m*E*v/(B*l)), ('2', 'η', B*l*v/(2*E)),
                 ('3', 't_1', t1), ('4', 'u', sp.sqrt(2*B*I0*l*D/m)), ('4', 'V', R*I0 + B*l*u), ('4', "η'", etap)], vals=vals)
print('OK')
