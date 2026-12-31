# 探査機：静水圧の式 dp/dz=-pMg/(RT) を数値積分して k=dlnp/dlnT を確かめ，表の3点の最小2乗で k を決め，Γ・v0・地表気圧を数値積分で求めて照合
import numpy as np
from scipy.integrate import solve_ivp
def k_num(M, g, R, G, Tg=3.0):
    s = solve_ivp(lambda z, y: [-y[0]*M*g/(R*(Tg - G*z))], [0, 0.3*Tg/G], [1.0], rtol=1e-12, atol=1e-14, dense_output=True)
    z1, z2 = 0.1*Tg/G, 0.2*Tg/G
    return np.log(s.sol(z1)[0]/s.sol(z2)[0])/np.log((Tg - G*z1)/(Tg - G*z2))
vals = [dict(M=1.3, g=0.7, R=1.1, Γ=0.4), dict(M=0.5, g=2.2, R=0.9, Γ=1.7)]
t = np.array([0, 400, 800.]); T = np.array([200, 220, 240.]); p = np.array([20.0, 29.3, 41.5])*1e3
k = np.polyfit(np.log(T), np.log(p), 1)[0]
M, g, R = 2.8e-2, 5.9, 8.31
kk = float(f'{k:.2g}'); G = M*g/(kk*R)
v0 = np.polyfit(t, T, 1)[0]/G
tg = 800 + (290 - 240)/np.polyfit(t, T, 1)[0]
s = solve_ivp(lambda z, y: [-y[0]*M*g/(R*(240 + G*(-z)))], [0, -(290 - 240)/G], [p[2]], rtol=1e-12)   # z は t=800 s の位置から上向き
pg = s.y[0, -1]
Gd = M*g/(3.5*R)
assert kk > 3.5                         # 安定
print(k, G*1e3, v0, tg, pg, Gd*1e3)
r2 = lambda v: float(f'{v:.2g}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'k', lambda sv: k_num(sv['M'], sv['g'], sv['R'], sv['Γ']))], vals=vals, tol=1e-6,
      skip={('2', 'kの値'): '下で照合', ('2', 'Γ（K/km）'): '下で照合', ('3', 'v_0'): '下で照合', ('4', 't'): '下で照合', ('4', 'p_g'): '下で照合', ('5', 'Γ_d（K/km）'): '下で照合'})
check(__file__, [('2', 'kの値', r2(k)), ('2', 'Γ（K/km）', r2(G*1e3)), ('3', 'v_0', r2(v0)), ('4', 't', r2(tg)), ('4', 'p_g', r2(pg)), ('5', 'Γ_d（K/km）', r2(Gd*1e3))], tol=1e-9,
      skip={('1', 'k'): '上で照合'})
