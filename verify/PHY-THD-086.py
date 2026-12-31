# 2部屋の圧縮と混合：断熱変化を dU=-p dV の常微分方程式で数値積分，混合は内部エネルギー保存で計算して照合
import numpy as np
from scipy.integrate import solve_ivp
def adi(nR, T, V1, V2):
    s = solve_ivp(lambda V, y: [-(nR*y[0]/V)/(1.5*nR)], [V1, V2], [T], rtol=1e-12, atol=1e-14)
    return s.y[0, -1]
def run(n, R, T0, V0):
    nR = n*R; p0 = nR*T0/V0
    TA = adi(nR, T0, V0, V0/8); pA = nR*TA/(V0/8); W1 = 1.5*nR*(TA - T0)
    Tf = (1.5*nR*TA + 1.5*nR*T0)/(1.5*2*nR); pf = 2*nR*Tf/(9*V0/8)
    T2 = adi(2*nR, T0, 2*V0, 9*V0/8); W2 = 1.5*2*nR*(T2 - T0)
    Tback = adi(2*nR, Tf, 9*V0/8, 2*V0)
    return TA, pA, W1, Tf, pf, T2, W2, Tback, p0
vals = [dict(n=1.2, R=1.0, T_0=0.9, V_0=1.4, p_0=1.2*0.9/1.4), dict(n=0.6, R=1.0, T_0=2.3, V_0=0.7, p_0=0.6*2.3/0.7)]
f = lambda k: (lambda s: run(s['n'], s['R'], s['T_0'], s['V_0'])[k])
u = run(1.0, 1.0, 1.0, 1.0)
print(u)
r2 = lambda v: float(f'{v:.2g}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'T_A', f(0)), ('1', 'p_A', f(1)), ('1', 'W_1', f(2)), ('2', 'T_f', f(3)), ('2', 'p_f', f(4)), ('3', 'T_2', f(5)), ('3', 'W_2', f(6))],
      vals=vals, tol=1e-7, skip={('3', 'W_2の倍率'): '下で照合', ('4', '温度の倍率'): '下で照合'})
check(__file__, [('3', 'W_2の倍率', r2(u[6])), ('4', '温度の倍率', r2(u[7]))], tol=1e-9,
      skip={('1', 'T_A'): '上', ('1', 'p_A'): '上', ('1', 'W_1'): '上', ('2', 'T_f'): '上', ('2', 'p_f'): '上', ('3', 'T_2'): '上', ('3', 'W_2'): '上'})
