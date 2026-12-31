# 液体窒素の蒸発冷却：質量と温度の連立を数値積分で（(2)），三重点での凍結を物質収支で（(3)），ポンプの能力を状態方程式で（(4)）
import sympy as sp
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

c, Lv, Lf = 2.0e3, 2.0e5, 2.5e4
T0, T1 = 77.0, 63.0
# (2) 有限の刻みで「Δm 蒸発 → 残りの (m-Δm) が冷える」を厳密に繰り返す（Δm を小さくした極限）
m, T, dm = 1.0, T0, 1e-6
while True:
    dT = Lv * dm / ((m - dm) * c)
    if T - dT < T1:
        frac = (T - T1) * c * (m) / (Lv + (T - T1) * c)   # 最後の端数（ほぼ線形）
        m -= frac; break
    m -= dm; T -= dT
ratio2 = m
# 微分方程式でも
so = solve_ivp(lambda t, y: [-c * y[0] / Lv], [0, T0 - T1], [1.0], rtol=1e-12)
assert abs(so.y[0][-1] - ratio2) < 1e-5, (so.y[0][-1], ratio2)
print('(2) M1/M0 =', ratio2)
# (3) 連立
ms, mv = sp.symbols('m_s m_v')
s = sp.solve([sp.Eq(mv * Lv, ms * Lf), sp.Eq(ms + mv, ratio2)], [ms, mv])
r3 = float(s[ms]); print('(3)', r3)
# (4)
mu, R, p1, S = 2.8e-2, 8.3, 1.25e4, 1.0e-4
n_rate = p1 * S / (R * T1)
P = Lv * mu * n_rate; print('(4) P_max =', P)
M0, cs, Lvs, T0s, T1s = sp.symbols('M_0 c L_v T_0 T_1')
mus, Ss, Rs, p1s, dT, dms, ms_ = sp.symbols('μ S R p_1 DeltaT Deltam m')
check(__file__, [
    ('1', 'Δm/m', cs * sp.Symbol('T') / Lvs),
    ('2', 'M_1', M0 * sp.exp(-cs * (T0s - T1s) / Lvs)),
    ('2', '倍', 0.87),
    ('3', '倍', 0.87 * Lv / (Lv + Lf)),
    ('4', 'P_max', mus * Lvs * p1s * Ss / (Rs * T1s)),
    ('4', '値', float(f'{P:.2g}')),   # 有効数字2桁に丸めて比べる
], vals=[{'c': 2000, 'L_v': 2e5, 'Δ': 1.0, 'T': 3, 'M_0': 1.3, 'T_0': 77, 'T_1': 63, 'μ': 0.028, 'p_1': 1.25e4, 'S': 1e-4, 'R': 8.3},
         {'c': 1500, 'L_v': 3e5, 'Δ': 1.0, 'T': 1.7, 'M_0': 0.4, 'T_0': 90, 'T_1': 40, 'μ': 0.004, 'p_1': 3e3, 'S': 2e-3, 'R': 8.31}], tol=1.5e-2)
assert abs(ratio2 - 0.87) < 0.005 and abs(r3 - 0.77) < 0.005 and abs(P - 13) < 0.5
