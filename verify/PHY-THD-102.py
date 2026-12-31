# 圧力鍋：表から飽和水蒸気圧を引き，弁の開く温度を全圧の比較で判定．突沸はエネルギー保存で
ps = {300: 3.6e3, 360: 6.2e4, 375: 1.08e5, 393: 2.0e5}
P0, A, m, g = 1.0e5, 9.8e-6, 0.10, 9.8
P1 = P0 + m*g/A
Tb = [T for T, p in ps.items() if abs(p - P1) < 1e-6*P1][0]
Ptot = lambda T: 1.0e5*T/300 + ps[T]
assert Ptot(360) < P1 < Ptot(375)
c, Lv, M, R = 4.2e3, 2.2e6, 18e-3, 8.3
dm = 1.0*c*(Tb - 373)/Lv
V = dm/M*R*373/P0
print(P1, Tb, Ptot(360), Ptot(375), dm, V)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'P_1', P1), ('2', '温度', Tb), ('3', '360Kでの圧力', Ptot(360)), ('3', '375Kでの圧力', Ptot(375)),
                 ('4', '質量', dm), ('4', '体積', V)], tol=1.5e-2)
