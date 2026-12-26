# 熱の収支を細かい時間刻みで追う（指数関数の式は使わない）
def cool(C, x, t, k=1.0, n=20000):
    dt = t / n
    for _ in range(n):          # 中点法
        xm = x - k * x / C * dt / 2
        x -= k * xm / C * dt
    return x
def first(C1, C2, x1, x2, t): return cool(C1 + C2, (C1*x1 + C2*x2) / (C1 + C2), t)
def later(C1, C2, x1, x2, t): return (C1*cool(C1, x1, t) + C2*x2) / (C1 + C2)
C1, C2, x1, x2 = 160.0, 40.0, 70.0, -15.0
lo, hi = 0.0, 1000.0            # 混ぜないコーヒーが 60 ℃（差 40）になる時間
for _ in range(50):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if cool(C1, x1, mid, n=2000) > 40 else (lo, mid)
t = lo
a, b = 20 + first(C1, C2, x1, x2, t), 20 + later(C1, C2, x1, x2, t)
print('先', a, '後', b, '混ぜた直後', 20 + (C1*x1 + C2*x2)/200)
assert round(a, 1) == 53.9 and abs(b - 49) < 1e-3
for t in (1, 30, 200, 900):     # (3) ミルクが室温以下なら、いつも先に入れる方が温かい
    for x2 in (0, -5, -20): assert first(C1, C2, 70, x2, t) > later(C1, C2, 70, x2, t)
s = 0.01                        # (4)(5) 短い時間
d = lambda x1, x2: first(C1, C2, x1, x2, s) - later(C1, C2, x1, x2, s)
assert d(70, 69) > 0 > d(70, 71) and d(-12, -13) > 0 > d(-12, -11) and abs(d(70, 70)) < 1e-6
