# 室内の空気を少しずつ暖めて外へ出す計算（エネルギー収支を直接足す）
import math
R, p, V, T0, T1 = 8.314, 1e5, 40.0, 280.0, 294.0
N = 200000; T = T0; n = p*V/(R*T); Q = 0; U0 = 2.5*n*R*T
for _ in range(N):
    T2 = T+(T1-T0)/N; n2 = p*V/(R*T2); Tm = (T+T2)/2
    Q += (2.5*n2*R*T2-2.5*n*R*T)+(n-n2)*(2.5*R*Tm+R*Tm)   # 室内の増加＋出た空気の内部エネルギー＋押しのける仕事
    T, n = T2, n2
print(Q, 3.5*p*V*math.log(T1/T0), '内部エネルギーの変化', 2.5*n*R*T-U0, '密閉', 2.5*p*V*(T1-T0)/T0)
assert abs(Q/(3.5*p*V*math.log(T1/T0))-1) < 1e-6 and f'{Q:.1e}' == '6.8e+05' and abs(2.5*n*R*T-U0) < 1e-3
