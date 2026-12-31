# 液体窒素容器：熱の流入・安全弁・閉じている間の温度上昇（蒸気の増加を含めた収支を数値で追う）・急な減圧での蒸発
import numpy as np
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

m, V, c, L, mu, R, g = 10.0, 5.0e-3, 2.0e3, 2.0e5, 2.8e-2, 8.3, 9.8
P = L * 0.090 / 3600
M = (2.0e5 - 1.0e5) * 1.0e-4 / g
Tv = np.interp(2.0e5, [1.0e5, 1.4e5, 2.0e5, 2.8e5], [77, 80, 84, 88])
t3 = m * c * (Tv - 77) / P / 3600
mv = lambda p, T: mu * p * V / (R * T)
dmv = mv(2.0e5, 84) - mv(1.0e5, 77)
ratio = dmv * L / (m * c * 7)
# 蒸気の増加も含めて：熱の収支 P dt = (m c + L d(mv)/dT) dT を，表の区分線形の p(T) で積分して開くまでの時間を比べる
pT = lambda T: np.interp(T, [77, 80, 84, 88], [1.0e5, 1.4e5, 2.0e5, 2.8e5])
def dTdt(t, y):
    T = y[0]; h = 1e-4
    dm_dT = (mv(pT(T + h), T + h) - mv(pT(T - h), T - h)) / (2 * h)
    return [P / (m * c + L * dm_dT)]
ev = lambda t, y: y[0] - 84; ev.terminal = True
so = solve_ivp(dTdt, [0, 1e6], [77.0], events=ev, max_step=50)
t_full = so.t_events[0][0]
print('(3) 近似', t3, 'h  蒸気込み', t_full / 3600, 'h  比', t_full / (t3 * 3600) - 1, ' (4) 比', ratio)
assert abs(t_full / (t3 * 3600) - 1 - ratio) < 0.003
# (5) 液体の減少も含めた厳密解 m e^{-cΔT/L} との比較
dm5 = m * c * 7 / L; dm5_exact = m * (1 - np.exp(-c * 7 / L))
print('(5)', dm5, dm5_exact)
check(__file__, [('1', 'P', P), ('2', 'M', float(f'{M:.2g}')), ('2', '温度', Tv), ('3', '時間', float(f'{t3:.2g}')),
                 ('4', '質量', float(f'{dmv:.2g}')), ('4', '倍', float(f'{ratio:.2g}')), ('5', '質量', dm5)], tol=1e-6)
