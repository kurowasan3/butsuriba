# 分子の漏れを時間刻みで追う（べき乗の式は使わない）。速さの平均は乱数で作った分子の速さから出す
import math, random
random.seed(1)
def vbar(M, n=200000): return sum(math.sqrt(sum(random.gauss(0, 1)**2 for _ in range(3))) for _ in range(n))/n/math.sqrt(M)
q = vbar(2)/vbar(4); print('平均の速さの比', q); assert abs(q - math.sqrt(2)) < 0.01
H = D = 1.0; dt = 1e-5; kH, kD = math.sqrt(2), 1.0
gone = None
while D/H < 10:
    dH, dD = kH*H*dt*(1 - kH*dt/2), kD*D*dt*(1 - kD*dt/2)
    H -= dH; D -= dD
    if gone is None and D < 0.5: gone = (1 - H)/(1 - D)
print('10倍になったとき残っている D2', D, 'H2', H); assert abs(D/3.86e-3 - 1) < 5e-3 and abs(H/3.86e-4 - 1) < 5e-3
print('半分漏れたときに集めた気体の比', gone); assert abs(gone - (1 - 0.5**math.sqrt(2))/0.5) < 1e-3 and round(gone, 2) == 1.25
r, n = 0.0072/0.9928, 0
while r/(1 + r) < 0.036: r *= math.sqrt(352/349); n += 1
print('段数', n); assert 375 <= n < 385
