# 温度センサー：C dT/dt = G(Ta−T) + Rs I² を数値積分して，5 % になる時間・一定の割合の昇温への遅れ・
# 2 つの電流での表示を求め，(3) は表示から逆算した G, Ta を元の値と比べる
import numpy as np
from scipy.integrate import solve_ivp
def run(C, G, Ta, P, T0, tmax, **kw):
    return solve_ivp(lambda t, y: [(G*(Ta(t) - y[0]) + P)/C], [0, tmax], [T0], rtol=1e-11, atol=1e-12, **kw)
C, G = 2.0e-3, 1.0e-3
ev = lambda t, y: (30 - y[0]) - 0.05*(30 - 10); ev.terminal = True
s = run(C, G, lambda t: 30.0, 0.0, 10.0, 100, events=ev); t5 = s.t_events[0][0]
tau = -2.0/np.log((30 - run(C, G, lambda t: 30.0, 0.0, 10.0, 2.0).y[0][-1])/20)
def lag(C, G, beta):
    s = run(C, G, lambda t: 20 + beta*t, 0.0, 20.0, 60*C/G)
    return 20 + beta*s.t[-1] - s.y[0][-1]
def readings(C, G, Ta, Rs, I):
    return run(C, G, lambda t: Ta, Rs*I*I, Ta, 80*C/G).y[0][-1]
print(t5, tau, lag(C, G, 0.5))
sets = [{'C': 2e-3, 'G': 1e-3, 'β': 0.5, 'R_s': 1e4, 'I_1': 1e-4, 'I_2': 3e-4, 'T_a': 21.0}, {'C': 5e-3, 'G': 4e-4, 'β': 0.2, 'R_s': 2e3, 'I_1': 2e-4, 'I_2': 5e-4, 'T_a': -3.0}]
for s_ in sets:
    s_['T_1'] = readings(s_['C'], s_['G'], s_['T_a'], s_['R_s'], s_['I_1']); s_['T_2'] = readings(s_['C'], s_['G'], s_['T_a'], s_['R_s'], s_['I_2'])
# (4) 半径を半分にしたときの τ と ずれの比（C∝a³, G∝a で数値積分）
def tau_of(C, G):
    s = run(C, G, lambda t: 1.0, 0.0, 0.0, C/G*1.0); return -s.t[-1]/np.log(1 - s.y[0][-1])
r_tau = tau_of(C/8, G/2)/tau_of(C, G)
r_off = (readings(C/8, G/2, 0.0, 1e4, 1e-4))/(readings(C, G, 0.0, 1e4, 1e-4))
# (5) 変化している最中：Ta(t) = 20 + 3 sin(0.2 t) として，表示と変化の速さから Ta を復元
s5 = run(C, G, lambda t: 20 + 3*np.sin(0.2*t), 0.0, 20.0, 40, dense_output=True)
tt = 31.0; Tn = s5.sol(tt)[0]; dT = (s5.sol(tt + 1e-5)[0] - s5.sol(tt - 1e-5)[0])/2e-5
assert abs(Tn + C/G*dT - (20 + 3*np.sin(0.2*tt))) < 1e-6
print(r_tau, r_off)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [
  ('1', 'τ', lambda s_: tau_of(s_['C'], s_['G'])), ('2', 'T_a-T', lambda s_: lag(s_['C'], s_['G'], s_['β'])),
  ('3', 'G', lambda s_: s_['G']), ('3', 'T_a', lambda s_: s_['T_a']),
  ('4', 'τの倍率', r_tau), ('4', 'ずれの倍率', r_off),
], vals=sets, tol=1e-6, skip={('1', 'τの値'): '下で照合', ('1', '時間'): '下で照合', ('2', '値'): '下で照合', ('5', '空気の温度'): '下で照合'})
check(__file__, [('1', 'τの値', tau), ('1', '時間', t5), ('2', '値', lag(C, G, 0.5)), ('5', '空気の温度', 25.0 + tau*0.30)], vals=sets[:1], tol=2e-3,
      skip={k: '上で照合' for k in [('1', 'τ'), ('2', 'T_a-T'), ('3', 'G'), ('3', 'T_a'), ('4', 'τの倍率'), ('4', 'ずれの倍率')]})
