# PHY-NEW-024 ドローンの最短時間：一定の向きの加速で P を通る (向き, 時刻) を数値で解き，
# ランダムな加速の仕方ではそれより早く P に届かないことを確かめる
import sys, pathlib, math
import numpy as np
from scipy.optimize import fsolve
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def best(v0, a0, P):
    def eq(z):
        th, t = z
        return [v0 * t + 0.5 * a0 * math.cos(th) * t * t - P[0], 0.5 * a0 * math.sin(th) * t * t - P[1]]
    cands = []
    for th0 in np.linspace(0.05, 2 * math.pi - 0.05, 24):
        for t0 in (1, 5, 20, 60):
            (th, t), info, ok, _ = fsolve(eq, [th0, t0], full_output=True)
            if ok == 1 and t > 0 and max(map(abs, eq([th, t]))) < 1e-9: cands.append((t, th % (2 * math.pi)))
    return min(cands)

T, th = best(3.0, 1.0, (0.0, 40.0)); print('T', T, 'angle', math.degrees(th))
ax, ay = math.cos(th), math.sin(th)
vE, vN = 3.0 + ax * T, ay * T
# ランダムな加速の仕方（区分的に一定）：時刻 0.97T までに P から 0.1 m 以内に入るものはない
rng = np.random.default_rng(1); n = 60; dt = 0.97 * T / n; closest = 1e9
for _ in range(3000):
    angs = rng.uniform(0, 2 * math.pi, n) if rng.random() < 0.5 else np.full(n, rng.uniform(0, 2 * math.pi)) + rng.normal(0, 0.3, n)
    mags = rng.uniform(0.5, 1.0, n)
    x = np.zeros(2); v = np.array([3.0, 0.0])
    for k in range(n):
        a = mags[k] * np.array([math.cos(angs[k]), math.sin(angs[k])])
        x = x + v * dt + 0.5 * a * dt * dt; v = v + a * dt
        closest = min(closest, np.hypot(x[0], x[1] - 40))
assert closest > 0.1, closest
def dev(a0, t, n=20000):   # 一定の向きに a0 で加速したときの C からのずれを時間を刻んで求める
    dt = t / n; u = 0.0; s = 0.0
    for _ in range(n): s += (u + 0.5 * a0 * dt) * dt; u += a0 * dt
    return s
vals = [{'v_0': 3.0, 'a_0': 1.0, 'D': 40.0, 't': 2.0}, {'v_0': 1.7, 'a_0': 0.6, 'D': 13.0, 't': 3.5}]
check(__file__, [
    ('1', 'r', lambda s: dev(s['a_0'], s['t'])),
    ('2', 'T', lambda s: best(s['v_0'], s['a_0'], (0.0, s['D']))[0]), ('2', 'T の値', T),
    ('3', 'sinθ', -ax),                     # 真北から西へ測った角：西向き成分 = sinθ
    ('3', '東向きの成分', vE), ('3', '北向きの成分', vN),
    ('4', '時間', best(3.0, 1.0, (-36.0, 0.0))[0]),
], vals=vals, tol=1e-6)
