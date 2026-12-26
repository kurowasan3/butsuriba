# 実物と模型の運動をそれぞれ積分し，時間 √n 倍・長さ n 倍に読みかえて比べる
import math
g, n = 9.8, 25.0
def fall(L, a, C, p, t_end, N=20000):          # 質量は a^3（密度1），抵抗 C a^2 v^2 (p=2) / C a v (p=1)
    v = y = 0; dt = t_end/N
    for _ in range(N):
        f = lambda v: g-C*a**p*v**p/a**3
        k = f(v+f(v)*dt/2); y += (v+k*dt/2)*dt; v += k*dt
    return y, v
for C, p, same in ((0.0, 2, True), (0.3, 2, True), (0.3, 1, False)):
    y, v = fall(1, 1.0, C, p, 4.0); ym, vm = fall(1/n, 1/n, C, p, 4.0/math.sqrt(n))
    print(p, C, '映像での距離の比', ym*n/y, '速さの比', vm*math.sqrt(n)/v); assert (abs(ym*n/y-1) < 1e-3) == same
vt = lambda a, p: (g*a**3/(0.3*a**p))**(1/p)
assert abs(vt(1/n, 2)/vt(1, 2)-n**-.5) < 1e-9 and abs(vt(1/n, 1)/vt(1, 1)-n**-2) < 1e-9
assert abs(math.sqrt((1/n**3)/(1/n**2))-1/math.sqrt(n)) < 1e-12
