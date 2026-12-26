# 振り子の運動方程式を積分し、最下点で重心を短い時間で引き上げる（角運動量保存の式は使わない）
import math
g, l1, l2 = 9.8, 2.5, 2.3
def half(c0, lift=1e-4, dt=2e-5):
    """しゃがんで角 θ0 から出て、最下点で立ち、反対側の最高点へ。1−cosθ1 と、最下点でした仕事を返す"""
    th, w = -math.acos(c0), 0.0
    while th < 0:
        a = -g/l1*math.sin(th); w += a*dt/2; th += w*dt; w += -g/l1*math.sin(th)*dt/2
    n = 2000; h = lift/n; W = 0.0; l = l1; u = (l2 - l1)/lift
    for _ in range(n):            # 動径方向に引き上げる：コリオリの項 −2 l' ω / l、張力の仕事を積分
        w += -2*u*w/l*h/1; T = l*w*w + g*math.cos(th); W += T*(-u)*h; l += u*h; th += w*h
    while w > 0:
        a = -g/l2*math.sin(th); w += a*dt/2; th += w*dt; w += -g/l2*math.sin(th)*dt/2
    return math.cos(th), W
c0 = math.cos(math.radians(10)); c1, W = half(c0); k = (1 - c1)/(1 - c0)
print('倍率', k, (l1/l2)**3); assert abs(k/(l1/l2)**3 - 1) < 3e-3
net = W - g*(l1 - l2)*c1; print('仕事の和', net, g*l1*(c0 - c1)); assert abs(net/(g*l1*(c0 - c1)) - 1) < 5e-3
n, c = 0, c0
while c > math.cos(math.radians(45)): c, _ = half(c); n += 1
print('45°を超えるまで', n); assert n == 12
