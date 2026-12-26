# 2物体とばねの運動を時間刻みで積分し，解説の式（力積・エネルギー）とは別の道筋で確かめる
def run(muA, muB, k, d, m=1.0, g=9.8, dt=2e-6):
    xa = xb = va = vb = t = 0.0; ta = tb = None; pmax = 0
    while ta is None or tb is None:
        s = max(0.0, k*(d-xa-xb))
        if ta is None:
            va += (s-muA*m*g)/m*dt; xa += va*dt
            if va <= 0 and t > 0: va = 0; ta = t
        if tb is None:
            vb += (s-muB*2*m*g)/(2*m)*dt; xb += vb*dt
            if vb <= 0 and t > 0: vb = 0; tb = t
        t += dt
    return xa, xb, ta, tb, max(0.0, d-xa-xb)
mu, m, g = 0.2, 1.0, 9.8
k, d = 2000.0, 0.10
xa, xb, ta, tb, c = run(2*mu, mu, k, d)
print('[I]', xa, k*d*d/(6*mu*m*g), xb, k*d*d/(12*mu*m*g), ta/tb); assert c == 0
assert abs(xa/(k*d*d/(6*mu*m*g))-1) < 2e-3 and abs(ta/tb-1) < 1e-3
for k, d in ((600.0, 0.10), (2000.0, 0.10), (2e5, 0.01)):
    xa, xb, ta, tb, c = run(mu, mu, k, d); print('[II]', k, ta/tb, xa/xb, xa*mu*m*g/(k*d*d)); assert c == 0 and abs(ta/tb-2) < 3e-3
assert abs(xa/xb-4) < 0.05 and abs(xa*3*mu*m*g/(k*d*d)-1) < 0.01
