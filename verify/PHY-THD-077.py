# 潜水鐘：断熱圧縮を dU=-p dV の常微分方程式で p が p1 に達するまで積分し，定圧冷却・等温圧縮の仕事と熱を数値積分で求めて照合
import numpy as np
from scipy.integrate import solve_ivp, quad
def run(p0, T0, L, S, r):
    nR = p0*S*L/T0; Cv = 2.5
    ev = lambda V, y: nR*y[0]/V - r*p0; ev.terminal = True
    sol = solve_ivp(lambda V, y: [-(nR*y[0]/V)/(Cv*nR)], [S*L, S*L*1e-3], [T0], events=ev, rtol=1e-11, atol=1e-13)
    V1 = sol.t_events[0][0]; T1 = sol.y_events[0][0][0]
    W1 = Cv*nR*(T1 - T0)                                                          # 第1法則で厳密に置きかえ
    V2 = nR*T0/(r*p0)
    W2 = r*p0*(V1 - V2)
    Q = W1 + W2 - 0.0   # 終わりの温度は T0 なので ΔU=0 → Q=W（向きは放出）
    Q2 = quad(lambda T: 3.5*nR, T0, T1)[0]                                         # 定圧冷却の放熱を直接
    W0 = quad(lambda V: nR*T0/V, V2, S*L)[0]
    return V1/S, T1, V2/S, Q2, W1 + W2, W0
vals = [dict(L=1.3, T_0=1.7, r=3.1, p_0=1.1, S=0.6), dict(L=0.8, T_0=2.2, r=5.5, p_0=0.7, S=1.4)]
g = lambda k: (lambda s: run(s['p_0'], s['T_0'], s['L'], s['S'], s['r'])[k])
num = run(1.0, 280.0, 1.0, 1.0, 4.0)
print(num)
r2 = lambda v: float(f'{v:.2g}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'ℓ_1', g(0)), ('1', 'T_1', g(1)), ('3', 'ℓ_2', g(2)), ('3', 'Q', g(3)), ('4', 'W', g(4)), ('4', 'W_0', g(5))], vals=vals, tol=1e-7,
      skip={('2', 'ℓ_1/L'): '下で照合', ('2', 'T_1'): '下で照合', ('4', 'Wの倍率'): '下で照合', ('4', 'W_0の倍率'): '下で照合'})
check(__file__, [('2', 'ℓ_1/L', r2(num[0])), ('2', 'T_1', r2(num[1])), ('4', 'Wの倍率', r2(num[4])), ('4', 'W_0の倍率', r2(num[5]))], tol=1e-9,
      skip={('1', 'ℓ_1'): '上で照合', ('1', 'T_1'): '上で照合', ('3', 'ℓ_2'): '上で照合', ('3', 'Q'): '上で照合', ('4', 'W'): '上で照合', ('4', 'W_0'): '上で照合'})
