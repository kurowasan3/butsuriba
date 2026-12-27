# コイルとコンデンサーの微分方程式を積分し、定常になった後の振幅を読む（リアクタンスの式は使わない）
import math
def run(R, X=50.0, r=0.0, w=1.0, k=1.0, cyc=60, n=2000, ph=False):
    L, C = X/w, k/(X*w); G = 0 if R is None else 1/R
    f = lambda t, i, v: ((math.cos(w*t) - r*i - v)/L, (i - G*v)/C)
    i = v = t = 0.0; dt = 2*math.pi/w/n; mv = mi = p = 0.0; tv = 0
    for s in range(cyc*n):
        a = f(t, i, v); b = f(t+dt/2, i+a[0]*dt/2, v+a[1]*dt/2); c = f(t+dt/2, i+b[0]*dt/2, v+b[1]*dt/2); d = f(t+dt, i+c[0]*dt, v+c[1]*dt)
        i += (a[0]+2*b[0]+2*c[0]+d[0])*dt/6; v += (a[1]+2*b[1]+2*c[1]+d[1])*dt/6; t += dt
        if s >= (cyc-1)*n:
            if v > mv: mv, tv = v, t
            mi = max(mi, abs(i)); p += math.cos(w*t)*i/n
    return mv, mi, p, (tv*w) % (2*math.pi)
X = 50.0
for R in (10.0, 50.0, 150.0):
    v, i, p, ph = run(R); print(R, 'Rの電流', v/R, 1/X, '電源の電流', i, '電力', p, '遅れ', ph)
    assert abs(v/R*X - 1) < 2e-3 and abs(i - math.hypot(X, R)/X**2) < 2e-3*i and abs(p - R/2/X**2) < 3e-3*p and abs(ph - math.pi/2) < 5e-3
v = run(80.0, k=0.6)[0]; assert abs(v - 1/math.hypot(1 - .6, X/80)) < 2e-3
v = run(None, r=5.0, cyc=60)[0]; print('開いたとき', v, X/5); assert abs(v/(X/5) - 1) < 5e-3   # r を 5 Ω にして確かめる（比例関係 X/r）
w = 2*math.pi*50; print('L', X/w, 'C', 1/X/w); assert round(X/w, 2) == .16 and round(1/X/w*1e5, 1) == 6.4
