# 6通りの回路を複素数で計算し，測定に合うものが1つだけかを調べる
import cmath
E, w, inf = 10.0, 500.0, 1e12
def par(a, b): return a*b/(a+b)
ok = []
import itertools
val = {'R': [1, 5, 10, 20, 25, 50, 100], 'L': [.001*x for x in (1, 5, 10, 30, 60, 100)], 'C': [1e-6*x for x in (1, 10, 50, 80, 133, 500)]}
def Z(k, v, w): return v if k == 'R' else (1j*w*v if k == 'L' else (1/(1j*w*v) if w else inf))
for a, b in (('R', 'L'), ('R', 'C'), ('L', 'C')):
    for s in ('直列', '並列'):
        for x, y in itertools.product(val[a], val[b]):
            dc, ac = [(Z(a, x, q)+Z(b, y, q)) if s == '直列' else (par(Z(a, x, q), Z(b, y, q)) if Z(a, x, q)+Z(b, y, q) else 0) for q in (0, w)]
            Idc = E/abs(dc) if abs(dc) > 1e-9 else inf
            if abs(Idc-.5) < 1e-6 and abs(E/abs(ac)-.4) < 1e-6: ok.append((a, b, s, x, y))
print(ok); assert ok == [('R', 'L', '直列', 20, .03)]
z = lambda w: 20+1j*w*.03
print(E/abs(z(1000))); assert round(E/abs(z(1000)), 2) == .28
C = 1/(500*30); assert abs(E/abs(z(500)+1/(1j*500*C))-.4) < 1e-9; print(C)
I = lambda C: abs(E/z(500)+E*1j*500*C); best = min(range(1, 2000), key=lambda i: I(i*1e-7)); print(best*1e-7, I(best*1e-7)); assert best == 480 and abs(I(4.8e-5)-.32) < 1e-9
