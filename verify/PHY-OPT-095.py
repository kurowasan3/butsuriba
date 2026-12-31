# PHY-OPT-095：液中の点光源と浮かぶ球（光線を多数の向きに出して，球に当たるか・全反射するかを1本ずつ判定する）
import numpy as np, sympy as sp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def trace(n, R, h, N=400001):
    """鉛直上向きとの角 g の光線：球（中心 (0,0)，半径 R）に当たるか，液面 z=0 での位置，空気中へ出るか"""
    g = np.linspace(0, np.pi / 2 - 1e-9, N)
    d = np.stack([np.sin(g), np.cos(g)]); P = np.array([0.0, -h])
    b = P @ d; c = P @ P - R * R
    hit = b * b - c >= 0                              # 直線が球と交わる（液面より下の交点かどうかも確かめる）
    t1 = -b - np.sqrt(np.where(hit, b * b - c, 0))
    zhit = -h + t1 * d[1]; hit &= zhit <= 1e-12
    r = h * np.tan(g); out = (~hit) & (n * np.sin(g) < 1)
    return g, hit, r, out
ns, Rs, hs = sp.symbols('n R h', positive=True)
def r1(v):
    g, hit, r, out = trace(float(v[ns]), float(v[Rs]), float(v[hs])); return r[~hit].min()
def sina(v):
    g, hit, r, out = trace(float(v[ns]), float(v[Rs]), float(v[hs])); return np.sin(g[hit].max())
def r2(v):
    g, hit, r, out = trace(float(v[ns]), float(v[Rs]), float(v[hs])); return r[out].max()
vals = [{ns: 1.33, Rs: 1.0, hs: 2.1}, {ns: 1.5, Rs: 2.3, hs: 4.4}]
check(__file__, [('1', 'sinα', sina), ('1', 'r_1', r1), ('2', 'r_2', r2)], vals=vals, tol=2e-4,
      skip={k: '下で照合' for k in [('3', 'r_1'), ('3', 'r_2'), ('4', '割合'), ('5', 'h')]})
v = {ns: 1.25, Rs: 3.0, hs: 5.0}
g, hit, r, out = trace(1.25, 3.0, 5.0, 2000001)
frac = np.trapezoid(np.sin(g) * out, g) / 2          # 立体角の割合：∫ sin g dg / 2
# 条件 h>nR：出る光の有無が h=nR で切りかわる
for hh in (3.70, 3.80):
    assert (trace(1.25, 3.0, hh)[3].any()) == (hh > 3.75)
check(__file__, [('3', 'r_1', r1(v)), ('3', 'r_2', r2(v)), ('4', '割合', frac), ('5', 'h', 1.25 * 3.0)], vals={}, tol=2e-3,
      skip={('1', 'sinα'): '上で照合', ('1', 'r_1'): '上で照合', ('2', 'r_2'): '上で照合'})
