# 斜面方向の運動方程式を、相対速度の向きだけから時間刻みで解く（終端速度の式は使わない）
import math
g, m = 9.8, 1.0
def run(al, mu, u, T):
    w = x = heat = motor = grav = 0.0; dt = T/200000; a0 = None
    def f(w):
        s = math.hypot(u, w); F = mu*m*g*math.cos(al)
        return g*math.sin(al) - F*w/s/m, F*u/s, F*s       # 加速度、レールが押す力、熱の仕事率
    for _ in range(200000):
        k = f(w)[0]; wm = w + k*dt/2; a, G, Q = f(wm)
        if a0 is None: a0 = k
        w += a*dt; last = (G, Q)
    return w, a0, last
for al, mu, u in ((0.3, 0.5, 2.0), (0.5, 0.6, 1.0), (0.05, 0.6, 3.0)):
    w, a0, (G, Q) = run(al, mu, u, 60); t = math.tan(al); s = math.sqrt(mu*mu - t*t)
    print(w, u*t/s, G); assert abs(w - u*t/s) < 1e-6 and abs(a0 - g*math.sin(al)) < 1e-9
    assert abs(G - m*g*math.cos(al)*s) < 1e-6
    grav = m*g*math.sin(al)*w; assert abs(G*u + grav - Q) < 1e-6 and abs(grav/Q - t*t/mu**2) < 1e-6
    if al < 0.1: assert abs(w/(u*t/mu) - 1) < 0.01     # 遅いときの近似
v = 1.0; lo, hi = 0, 100                                  # 輪を抜く力が 1/5 になる回転
for _ in range(60):
    c = (lo + hi)/2; lo, hi = (c, hi) if v/math.hypot(v, c) > 0.2 else (lo, c)
print('回す速さ', lo); assert round(lo, 1) == 4.9
