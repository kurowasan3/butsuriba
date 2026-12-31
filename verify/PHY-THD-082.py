# 気泡のサイクル：断熱過程を dU=-P dV の常微分方程式で数値積分し，各状態と熱量・仕事を照合（γ を変えて空気の場合も）
import numpy as np
from scipy.integrate import solve_ivp, quad
def adi(P, T, V1, V2, g):
    nR = P*V1/T; Cv = 1/(g - 1)
    s = solve_ivp(lambda V, y: [-(nR*y[0]/V)/(Cv*nR)], [V1, V2], [T], rtol=1e-12, atol=1e-14)
    T2 = s.y[0, -1]; return nR*T2/V2, T2
def cycle(P0, T0, a, g=5/3):
    V1 = 4/3*np.pi*a**3; V2 = 8*V1; nR = P0*V1/T0; Cv = 1/(g - 1)
    PB, TB = adi(P0, T0, V1, V2, g)
    QBC = Cv*nR*(T0 - TB); PC = nR*T0/V2
    PD, TD = adi(PC, T0, V2, V1, g)
    QDA = Cv*nR*(TD - T0)
    W = (Cv*nR*(T0 - TB))*(-1) + Cv*nR*(TD - T0)      # 断熱で水がする仕事の和：-(A→B で気体がする仕事) + (C→D でされる仕事)
    return PB, TB, QBC, PC, PD, TD, W, QDA
vals = [dict(P_0=1.3, T_0=0.9, a=0.7), dict(P_0=0.6, T_0=2.1, a=1.2)]
f = lambda k: (lambda s: cycle(s['P_0'], s['T_0'], s['a'])[k])
TD300 = cycle(1.0, 300.0, 1.0)[5]
air = cycle(1.0, 1.0, 1.0, 1.4)[5]
noBC = adi(*adi(1.0, 1.0, 1.0, 8.0, 5/3), 8.0, 1.0, 5/3)[1]    # B からすぐにつぶれた場合（T_0=1）
print(TD300, air, noBC)
r2 = lambda v: float(f'{v:.2g}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'P_B', f(0)), ('1', 'T_B', f(1)), ('2', 'Q_BC', f(2)), ('2', 'P_C', f(3)), ('3', 'P_D', f(4)), ('3', 'T_D', f(5)),
                 ('4', 'W', f(6)), ('4', 'Q_DA', f(7)), ('5', '温度', lambda s: noBC*s['T_0'])], vals=vals, tol=1e-7,
      skip={('3', 'T_Dの値'): '下で照合', ('5', 'T_Dの倍率'): '下で照合'})
check(__file__, [('3', 'T_Dの値', r2(TD300)), ('5', 'T_Dの倍率', r2(air))], tol=1e-9,
      skip={('1', 'P_B'): '上', ('1', 'T_B'): '上', ('2', 'Q_BC'): '上', ('2', 'P_C'): '上', ('3', 'P_D'): '上', ('3', 'T_D'): '上', ('4', 'W'): '上', ('4', 'Q_DA'): '上', ('5', '温度'): '上'})
