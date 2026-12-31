# PHY-OPT-021 ピンホールカメラの最適な穴：幾何光学の光斑と回折による広がり（解説とは別に、数値の最小化と厳密な距離で確かめる）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np, sympy as sp
from scipy.optimize import minimize_scalar
from anscheck import check
a, b, lam, rho, H, y = sp.symbols('a b lambda rho H y', positive=True)
# (1) 物体上の点 (−a, 0) から穴の両端 (0, ±ρ) を通る直線がスクリーン x=b で切る点の間隔
yb = lambda yh: yh + (yh - 0) * b / a
spot = sp.simplify(yb(rho) - yb(-rho))
img = H * b / a                                   # 中心を通る光線の相似
# (2) 厳密な距離の差を y の1次まで展開
dL = sp.sqrt(b**2 + (y + rho)**2) - sp.sqrt(b**2 + (y - rho)**2)
dL1 = sp.simplify(sp.series(dL.subs({y: sp.Symbol('t') * y, rho: sp.Symbol('t') * rho}), sp.Symbol('t'), 0, 3).removeO().subs(sp.Symbol('t'), 1))
spread = 2 * sp.solve(sp.Eq(dL1, lam), y)[0]
# (3) 数値で w(ρ) を最小化
def wmin(lv, bv, av=np.inf):
    g = 1 if np.isinf(av) else (av + bv) / av
    r = minimize_scalar(lambda r: 2 * r * g + lv * bv / r, bounds=(1e-7, 1e-2), method='bounded', options={'xatol': 1e-12})
    return r.x, r.fun
r3, w3 = wmin(5.0e-7, 0.16)
assert abs(r3 - 2.0e-4) < 1e-8 and abs(w3 - 8.0e-4) < 1e-9
# (4) 最適な穴での中心と縁の光路差（厳密）
lv, bv = 5.0e-7, 0.16
assert abs((np.sqrt(bv**2 + r3**2) - bv) / (lv / 4) - 1) < 1e-4
# (5) 有限の距離：数値最小化で ρ と X
sets = [{a: 3.0, b: 0.2, lam: 5e-7, H: 0.4, y: 1e-4, rho: 3e-4}, {a: 0.7, b: 0.45, lam: 6.3e-7, H: 0.1, y: 2e-4, rho: 1e-4}]
def num(f):
    return lambda v: f(v[a], v[b], v[lam])
r5 = num(lambda A, B, L: wmin(L, B, A)[0]); X5 = num(lambda A, B, L: wmin(L, B, A)[1] * A / B)
Xlim = num(lambda A, B, L: wmin(L, 1e6 * A, A)[1] * A / (1e6 * A))
r3f = num(lambda A, B, L: wmin(L, B)[0]); w3f = num(lambda A, B, L: wmin(L, B)[1])
check(__file__, [('1', '光斑の直径', spot), ('1', '像の大きさ', img), ('2', '光路差', dL1), ('2', '広がりの直径', spread),
                 ('3', 'ρ', r3f), ('3', 'w の最小値', w3f), ('3', 'ρ の数値', r3 * 1e3), ('3', 'w の最小値の数値', w3 * 1e3),
                 ('4', 'ΔL', lam / 4), ('4', 'ρ_1', sp.solve(sp.Eq(rho**2 / (2 * b), lam / 2), rho)[0]),
                 ('5', 'ρ', r5), ('5', 'X', X5), ('5', 'X の極限', Xlim)],
      vals=sets, tol=2e-5)
