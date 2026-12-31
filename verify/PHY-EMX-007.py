# 水滴の誘導帯電：容器（電気容量 Cc を仮定）に水滴が1個ずつ電荷を運び，抵抗で放電する過程を時間を追って計算し，平均の電位を求める
import numpy as np, sympy as sp
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

k = 9.0e9; r = 1.5e-3; V0 = 3.0e3; f = 20.0; R = 5.0e10; h = 0.50; m = 1.4e-5; g = 9.8
q = brentq(lambda q: -V0 + k*q/r, -1, 1)          # 水滴の電位 0 の条件
Cc = 3.0e-11; tauRC = R*Cc                          # 容器の電気容量（結果によらない）
dt = 1/f; V = 0.0; Vs = []
for n in range(20000):
    V += q/Cc                                       # 水滴が入る
    # 次の水滴までの放電：平均をとるため細かく記録
    ts = np.linspace(0, dt, 50, endpoint=False)
    Vs.extend(V*np.exp(-ts/tauRC))
    V *= np.exp(-dt/tauRC)
Vavg = np.mean(Vs[-50*2000:])
Iavg = Vavg/R
heat_per_drop = np.mean(np.array(Vs[-50*2000:])**2)/R/f     # 1個あたりのジュール熱（平均）
print('V', Vavg, 'qV', q*Vavg, heat_per_drop)
ratio = q*Vavg/(m*g*h)
# 水滴を半分の半径に：同じ体積流量 → 数 8 倍，電荷 1/2
q2 = brentq(lambda q: -V0 + k*q/(r/2), -1, 1); I2 = 8*f*q2
eps0, rs, V0s = sp.symbols('ε_0 r V_0', positive=True)
check(__file__, [('1', 'q', 4*sp.pi*eps0*rs*V0s), ('1', 'qの値', q), ('2', 'I', Iavg), ('2', 'V', Vavg),
                 ('3', 'qV', q*Vavg), ('3', '比', ratio), ('5', '倍率', I2/(f*q))],
      vals=[{eps0: 0.8, rs: 1.3, V0s: 2.1}, {eps0: 1.7, rs: 0.4, V0s: 0.9}], tol=1.5e-2)
