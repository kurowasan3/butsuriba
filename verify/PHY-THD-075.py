# 吐く息の霧：表を区分的1次式で補間し，凝結量 m と温度上昇のつり合いを brentq で解いて照合
import numpy as np
from scipy.optimize import brentq
Ts = [0, 5, 10, 15, 20, 25, 30, 35]; rs = [4.8, 6.8, 9.4, 12.8, 17.3, 23.0, 30.4, 39.6]
rhos = lambda t: float(np.interp(t, Ts, rs))
out = rhos(0)*0.5; br = rhos(35)
x = 2/7; Tm = x*35 + (1 - x)*0; rm = x*br + (1 - x)*out
RH = rm/rhos(Tm)*100
m3 = rm - rhos(Tm)
k = 1e-3*2.5e6/1.3e3            # 1 g/m³ の凝結による温度上昇 [K]
m4 = brentq(lambda m: (rm - m) - rhos(Tm + k*m), 0, m3)
o5 = rhos(30)*0.6; r5 = (br + o5)/2; T5 = 32.5
assert r5 < rhos(30) <= rhos(T5)          # (5) 霧はできない
print(out, br, Tm, rm, RH, m3, m4, Tm + k*m4)
r2 = lambda v: float(f'{v:.2g}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', '外気（g/m³）', out), ('1', '吐く息（g/m³）', br), ('2', '温度', Tm), ('2', '水蒸気密度（g/m³）', float(f'{rm:.3g}')),
                 ('2', '相対湿度（%）', r2(RH)), ('3', '霧', r2(m3)), ('4', '霧', r2(m4))], tol=1e-6)
