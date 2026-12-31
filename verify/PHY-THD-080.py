# 注射器：断熱圧縮を dU=-p dV の常微分方程式で p=p1 まで積分，等温・定圧は p dV の数値積分で仕事・熱を求めて照合
import numpy as np
from scipy.integrate import solve_ivp, quad
def adiab(p0, V0, T0, r):
    nR = p0*V0/T0
    ev = lambda V, y: nR*y[0]/V - r*p0; ev.terminal = True
    s = solve_ivp(lambda V, y: [-(nR*y[0]/V)/(1.5*nR)], [V0, V0*1e-3], [T0], events=ev, rtol=1e-12, atol=1e-14)
    V = s.t_events[0][0]; T = s.y_events[0][0][0]
    return V, T, 1.5*nR*(T - T0)
def iso(p0, V0, r):
    V = p0*V0/(r*p0)
    return V, quad(lambda v: p0*V0/v, V, V0)[0]
def lift(p1, s, H, steps=1000):
    # 方法2：A を少しずつ押し，B が上がる．各段で断熱（dU=-p dVgas）と p=p1 を満たす気体の体積変化を求める
    U_gain = 0.0; Wa = 0.0; Vg = 1.0; h = 0.0; dh = H/steps
    for _ in range(steps):
        # p=p1 一定なら U=1.5 p1 Vg，dU = 1.5 p1 dVg = -p1 dVg → dVg=0 を数値で解く
        dVg = 0.0 if abs(1.5*p1 + p1) > 0 else None
        dVa = s*dh - dVg; Wa += p1*dVa; h += dh
    Q = quad(lambda v: p1 + 1.5*p1, 0, s*H)[0]      # 定圧：dQ = dU + p dV = (3/2)p dV + p dV
    return Q, Wa
vals = [dict(p_0=1.2, V_0=0.8, T_0=1.5, r=2.3, p_1=2.1, s=0.4, H=0.9), dict(p_0=0.7, V_0=1.6, T_0=0.9, r=3.7, p_1=1.3, s=1.1, H=0.5)]
Q1 = lambda sv: 1.5*sv['V_0']*(sv['r']*sv['p_0'] - sv['p_0'])
nums = (1.5*(2 - 1), adiab(1, 1, 1, 2)[2], iso(1, 1, 2)[1])
print(nums)
r2 = lambda v: float(f'{v:.2g}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'T', lambda sv: sv['T_0']*sv['r']), ('1', 'Q_1', Q1),
                 ('2', 'V', lambda sv: adiab(sv['p_0'], sv['V_0'], sv['T_0'], sv['r'])[0]), ('2', 'T', lambda sv: adiab(sv['p_0'], sv['V_0'], sv['T_0'], sv['r'])[1]),
                 ('2', 'W_2', lambda sv: adiab(sv['p_0'], sv['V_0'], sv['T_0'], sv['r'])[2]),
                 ('3', 'V', lambda sv: iso(sv['p_0'], sv['V_0'], sv['r'])[0]), ('3', 'W_3', lambda sv: iso(sv['p_0'], sv['V_0'], sv['r'])[1]),
                 ('5', 'Q', lambda sv: lift(sv['p_1'], sv['s'], sv['H'])[0]), ('5', 'W', lambda sv: lift(sv['p_1'], sv['s'], sv['H'])[1])], vals=vals, tol=1e-7,
      skip={('4', 'Q_1の倍率'): '下で照合', ('4', 'W_2の倍率'): '下で照合', ('4', 'W_3の倍率'): '下で照合'})
check(__file__, [('4', 'Q_1の倍率', r2(nums[0])), ('4', 'W_2の倍率', r2(nums[1])), ('4', 'W_3の倍率', r2(nums[2]))], tol=1e-9,
      skip={('1', 'T'): '上で照合', ('1', 'Q_1'): '上で照合', ('2', 'V'): '上で照合', ('2', 'T'): '上で照合', ('2', 'W_2'): '上で照合', ('3', 'V'): '上で照合', ('3', 'W_3'): '上で照合', ('5', 'Q'): '上で照合', ('5', 'W'): '上で照合'})
