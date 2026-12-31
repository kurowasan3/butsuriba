# 断続発熱：C dT/dt = P(t) − G(T−T0) を周期状態まで数値積分（区間ごとに積分）して，平均・上下の幅・最高温度を測る
import numpy as np
from scipy.integrate import solve_ivp
def periodic(C, G, T0, P, D, tp, ncyc=None):
    tau = C/G; n = ncyc or int(40*tau/tp) + 20
    T = T0; f = lambda Pw: (lambda t, y: [(Pw - G*(y[0] - T0))/C])
    for k in range(n):
        T = solve_ivp(f(P), [0, D*tp], [T], rtol=1e-12, atol=1e-12).y[0][-1]
        T = solve_ivp(f(0.0), [0, (1 - D)*tp], [T], rtol=1e-12, atol=1e-12).y[0][-1]
    a = solve_ivp(f(P), [0, D*tp], [T], rtol=1e-12, atol=1e-12, dense_output=True)
    b = solve_ivp(f(0.0), [0, (1 - D)*tp], [a.y[0][-1]], rtol=1e-12, atol=1e-12, dense_output=True)
    ta = np.linspace(0, D*tp, 4001); tb = np.linspace(0, (1 - D)*tp, 4001)
    ya, yb = a.sol(ta)[0], b.sol(tb)[0]
    mean = (np.trapezoid(ya, ta) + np.trapezoid(yb, tb))/tp
    return mean, max(ya.max(), yb.max()), min(ya.min(), yb.min())
C, G, T0, P = 50.0, 0.50, 25.0, 20.0
s = solve_ivp(lambda t, y: [(P - G*(y[0] - T0))/C], [0, 1e4], [T0], rtol=1e-12, atol=1e-12)
Tinf = s.y[0][-1]
ev = lambda t, y: y[0] - 60; ev.terminal = True
t60 = solve_ivp(lambda t, y: [(P - G*(y[0] - T0))/C], [0, 1e4], [T0], events=ev, rtol=1e-12, atol=1e-12).t_events[0][0]
m3, hi3, lo3 = periodic(C, G, T0, P, 0.5, 2.0)
m5, hi5, lo5 = periodic(C, G, T0, P, 0.5, 2*C/G*np.log(3))
print(Tinf, t60, m3, hi3 - lo3, m5, hi5)
sets = [{'T_0': 20.0, 'P': 15.0, 'G': 0.4, 'C': 80.0, 'D': 0.3, 't_p': 1.0}, {'T_0': 30.0, 'P': 8.0, 'G': 0.2, 'C': 30.0, 'D': 0.7, 't_p': 0.5}]
# (4) 長い周期でも平均が T0 + DP/G になること
for D, tp in [(0.3, 500.0), (0.8, 1000.0)]:
    m, _, _ = periodic(C, G, T0, P, D, tp, ncyc=30); assert abs(m - (T0 + D*P/G)) < 1e-4, m
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [
  ('3', '平均の温度', lambda v: periodic(v['C'], v['G'], v['T_0'], v['P'], v['D'], v['t_p'])[0]),
  ('3', 'ΔT', lambda v: (lambda r: r[1] - r[2])(periodic(v['C'], v['G'], v['T_0'], v['P'], v['D'], v['t_p']))),
], vals=sets, tol=1.5e-3, skip={('1', 'T_∞'): '下で照合', ('1', 'τ'): '下で照合', ('2', '時刻'): '下で照合', ('3', '平均の温度の値'): '下で照合', ('3', 'ΔTの値'): '下で照合', ('5', 'T_max'): '下で照合'})
check(__file__, [('1', 'T_∞', Tinf), ('1', 'τ', C/G), ('2', '時刻', t60), ('3', '平均の温度の値', m3), ('3', 'ΔTの値', hi3 - lo3), ('5', 'T_max', hi5)],
      vals=sets[:1], tol=1.5e-2, skip={('3', '平均の温度'): '上で照合', ('3', 'ΔT'): '上で照合'})
