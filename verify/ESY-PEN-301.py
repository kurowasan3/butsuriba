# 糸を固いばねで置きかえ、重力・ローレンツ力・ばねの力だけで運動を積分する（張力の式は使わない）
import math
g = l = m = 1.0
def run(ca, b, K=4e5, dt=2e-5):     # b = qB。右側の角 α から放し、左の端で折り返して戻る
    a = math.acos(ca); r0 = l + m*g*ca/K; x, y, vx, vy = r0*math.sin(a), -r0*ca, 0.0, 0.0
    lo = [9, 0]; out = {}; t = 0; left = None; px = x
    def acc(x, y, vx, vy):          # B は紙面の表から裏（−z）：F = q v×B = b(−vy, vx)
        r = math.hypot(x, y); s = K*(r - l)
        return -s*x/r - b*vy, -s*y/r + b*vx - g
    while t < 20:
        ax, ay = acc(x, y, vx, vy); hx, hy = vx + ax*dt/2, vy + ay*dt/2
        x += hx*dt; y += hy*dt; ax, ay = acc(x, y, hx, hy); vx, vy = hx + ax*dt/2, hy + ay*dt/2; t += dt
        r = math.hypot(x, y); T = K*(r - l)
        going = 'back' if left else 'go'
        if px*x < 0: out[going] = T
        px = x
        if T < lo[0] and t > 0.05: lo = [T, -y/r, going]
        if left is None and vx > 0 and t > 0.1: left = (t, -y/r)
        if left and vx < 0 and t > left[0] + 0.1: break
        if T < -0.02: break
    return lo, out, left, t
for ca in (0.5, 0.3):
    bc = math.sqrt(6*g*ca/l); lo, *_ = run(ca, bc); print(ca, '臨界', lo, '予想の位置', 4*ca/3)
    assert abs(lo[0]) < 0.01 and abs(lo[1] - 4*ca/3) < 0.05 and lo[2] == 'back'
    assert run(ca, 0.9*bc)[0][0] > 0.02 and run(ca, 1.1*bc)[0][0] < -0.01
ca = 0.9; bc = (3 - 2*ca)*math.sqrt(g/(2*l*(1 - ca))); lo, *_ = run(ca, bc); print(ca, '臨界', lo); assert abs(lo[0]) < 0.02 and lo[1] > 0.995
lo, out, left, T1 = run(0.5, 0.8); _, _, left0, T0 = run(0.5, 0.0); v = 1.0
print('最下点の張力', out, '折り返し', left, '周期', T1, T0)
assert abs(out['go'] - (2 + 0.8)) < 0.02 and abs(out['back'] - (2 - 0.8)) < 0.02 and abs(T1 - T0) < 2e-3 and abs(left[1] - 0.5) < 2e-3
