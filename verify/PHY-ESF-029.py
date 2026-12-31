# ケルビンの水滴発電機：水滴を1個ずつ落とす離散的なシミュレーションで電位の増え方とエネルギーの収支を確かめる
import numpy as np, sympy as sp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

C, beta, n = 20e-12, 0.50e-12, 20.0
V1, V2 = 1.0, -1.0 + 1e-9
t, dt = 0.0, 1/n
W_drops = 0.0
while V1 < 1.0e4:
    q1 = -beta*V2; q2 = -beta*V1                  # 輪 R1 は C2 の電位，輪 R2 は C1 の電位
    W_drops += q1*(V1 + q1/(2*C)) + q2*(V2 + q2/(2*C))   # 水滴を電位 0 から缶の電位まで運ぶ仕事（入る間の電位の上昇を含める）
    V1 += q1/C; V2 += q2/C; t += dt
print('時間', t)
# 離散の1滴ごとの増加率 (1+β/C) と連続の近似 e^{t/τ}
tau = C/(n*beta)
t_cont = tau*np.log(1e4)
assert abs(t - t_cont)/t_cont < 0.05
E_el = 0.5*C*V1**2 + 0.5*C*V2**2 - (0.5*C*1.0 + 0.5*C*1.0)
assert abs(W_drops - E_el)/E_el < 1e-6                 # 水滴にされた仕事＝静電エネルギーの増加
M, g, H = 5.0e-5, 9.8, 0.20
Vmax = np.sqrt(M*g*H/beta)
P = 2*n*beta*1e4**2
bb, VV, CC, nn, MM, gg, HH = sp.symbols('β V C n M g H', positive=True)
vals = [{bb: 0.3, VV: 2.0, CC: 1.7, nn: 3, MM: 0.8, gg: 9.8, HH: 0.4}, {bb: 1.2, VV: 0.7, CC: 0.4, nn: 5, MM: 2.1, gg: 1.3, HH: 2.2}]
check(__file__, [('1', 'q', bb*VV), ('2', 'τ', CC/(nn*bb)), ('3', 'V_max', sp.sqrt(MM*gg*HH/bb)), ('4', 'P', 2*nn*bb*VV**2)], vals=vals, tol=1e-6,
      skip={('2', '時間'): '下で比べる', ('3', '値'): '下で比べる', ('4', '値'): '下で比べる'})
check(__file__, [('2', '時間', 2.0*4*2.30), ('3', '値', Vmax), ('4', '値', P)], vals=vals, tol=2.5e-2,
      skip={('1', 'q'): '上で比べた', ('2', 'τ'): '上で比べた', ('3', 'V_max'): '上で比べた', ('4', 'P'): '上で比べた'})
