# 2容器の蒸発：飽和蒸気圧を温度について単調に内挿した曲線で露点を数値で探し，各量を状態方程式から計算して照合
import math
from scipy.optimize import brentq
R, V, T1, T2 = 8.3, 8.3e-3, 300.0, 290.0
ps = {300.0: 3.6e3, 290.0: 2.0e3}; L = 4.4e4; ntot = 2.7e-2
nA = ps[T1] * V / (R * T1)
nsat3 = ps[T1] * 3 * V / (R * T1); assert nsat3 > ntot                  # すべて蒸発
RH = ntot * R * T1 / (3 * V) / ps[T1]
Q = (ntot - nA) * (L - R * T1)
# 露点：ln p_s を 1/T について直線で内挿（クラウジウス＝クラペイロン型）して，分圧と等しくなる温度
a = (math.log(ps[T1]) - math.log(ps[T2])) / (1 / T2 - 1 / T1)
psT = lambda T: ps[T1] * math.exp(-a * (1 / T - 1 / T1))
Td = brentq(lambda T: ntot * R * T / (3 * V) - psT(T), T2, T1); assert T2 < Td < T1
nl = ntot - ps[T2] * 3 * V / (R * T2)
# 真空の場合も同じ：分圧は空気によらない（空気の量を変えても nsat は同じ）
r2 = lambda x: float(f'{x:.2g}')
print(nA, RH, Q, Td, nl)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'n_A', r2(nA)), ('2', '相対湿度（%）', r2(RH * 100)), ('3', 'Q', r2(Q)), ('4', 'n_l', r2(nl))])
