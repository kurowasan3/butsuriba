# ロープを短いまっすぐな節に分け、節ごとの力のつり合いだけで形を作る（T = H + λgy は使わない）
import math
g, lam = 9.8, 1.0
def half(H, stop, ds=1e-4):
    """最下点（張力 H）から、stop(φ, s, y) まで積み上げる。長さ・高さ・張力を返す"""
    V = s = y = 0.0
    while True:
        Vm = V + lam*g*ds/2; r = math.hypot(H, Vm); y += ds*Vm/r; s += ds; V += lam*g*ds
        if stop(math.atan2(V, H), s, y): return s, y, math.hypot(H, V)
th = math.radians(30); L = 20.0; H = lam*L*g/2/math.tan(th)
s, h, T = half(H, lambda p, s, y: s >= L/2 - 1e-9)
print('たるみ', h, L/2*math.tan(th/2), '端の張力', T); assert abs(h - 2.679) < 1e-3 and abs(T - lam*L*g/2/math.sin(th)) < 1e-2 and abs(T - H - lam*g*h) < 1e-2
l = T/lam/g; assert abs((l - h) - L/2/math.tan(th)) < 1e-3   # 端は最下点より低い
H = 30.0; a = half(H, lambda p, s, y: p >= math.radians(60)); b = half(H, lambda p, s, y: p >= math.radians(45))
la, lb = a[2]/lam/g, b[2]/lam/g; D = a[1] - b[1]
print('端の高さ', a[1] - la, b[1] - lb); assert abs((a[1] - la) - (b[1] - lb)) < 1e-3
d = la - a[1]; S = a[0] + b[0] + la + lb
print('d/D', d/D, 'S/D', S/D); assert abs(d/D - (2 + math.sqrt(2))/2) < 1e-3 and abs(S/D - (2 + math.sqrt(2))*(3 + math.sqrt(2) + math.sqrt(3))/2) < 3e-3
lo, hi = 100.0, 1e5                                        # 電線：たるみ 0.40 m になる張力
for _ in range(40):
    H = (lo + hi)/2; h = half(H, lambda p, s, y: s >= 25 - 1e-9, 1e-2)[1]; lo, hi = (H, hi) if h > 0.4 else (lo, H)
print('電線の張力', lo, lo/(50*g)); assert abs(lo/(50*g) - 15.62) < 0.02
