# 温度の時間変化を直接計算して、一定に近づくか・上がり続けるかを見る（つり合いの式は使わない）
import math
R0, h, al, be, C = 2.0, 0.5, 4.0e-3, 0.03, 1.0
def run(P, T=400.0, dt=0.002, cap=1e6):
    th = 0.0
    for _ in range(int(T/dt)):
        k1 = (P(th) - h*th)/C; k2 = (P(th + k1*dt) - h*(th + k1*dt))/C
        th += (k1 + k2)/2*dt
        if th > cap: return math.inf
    return th
wire = lambda th: R0*(1 + al*th)
sem = lambda th: R0/(1 + be*th)
Ic = math.sqrt(h/(al*R0))
a = run(lambda th: (Ic/math.sqrt(2))**2*wire(th)); print('I=Ic/√2', a, 1/al); assert abs(a - 250) < 0.01
assert run(lambda th: (1.1*Ic)**2*wire(th)) == math.inf
b = run(lambda th: 0.8*Ic**2*wire(th)); print('融ける電流', b); assert abs(b - 1000) < 1
for V in (5, 50, 500):          # 定電圧：いつも一定に近づく
    c = run(lambda th: V*V/wire(th)); f = (-1 + math.sqrt(1 + 4*al*V*V/(h*R0)))/(2*al); print(V, c, f); assert abs(c - f) < 1e-3*f
Vc = math.sqrt(h*R0/be)
d = run(lambda th: (0.9*Vc)**2/sem(th)); V = 0.9*Vc; assert abs(d - V*V/(h*R0 - be*V*V)) < 1e-2
assert run(lambda th: (1.1*Vc)**2/sem(th)) == math.inf
P = lambda R, r, E: E*E*R/(R + r)**2
for r, ok in ((0.5*R0, False), (0.99*R0, False), (R0, True), (3*R0, True)):
    v = [P(R0*k/2000, r, 1.0) for k in range(2000, 0, -1)]
    assert all(y <= x + 1e-15 for x, y in zip(v, v[1:])) == ok
for E in (10, 100, 1000): assert run(lambda th: P(sem(th), R0, E)) <= E*E/(4*R0)/h + 1e-6
print('OK')
