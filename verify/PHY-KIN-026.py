# 風と対気速さ：G_i = w + u e_i を未知数 (w_x, w_y, u, 機首の角 θ_i) の連立方程式として数値で解く
import numpy as np
from scipy.optimize import least_squares
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def solve(G, heads=None, x0=(0, 0, 30)):
    G = np.array(G, float); n = len(G)
    def res(p):
        wx, wy, u = p[:3]; th = heads if heads is not None else p[3:]
        return np.concatenate([[wx + u*np.cos(t) - g[0], wy + u*np.sin(t) - g[1]] for t, g in zip(th, G)])
    p0 = list(x0) + ([] if heads is not None else [np.arctan2(g[1], g[0]) for g in G])
    r = least_squares(res, p0, xtol=1e-14, ftol=1e-14, gtol=1e-14)
    assert np.max(np.abs(r.fun)) < 1e-8
    return r.x
s1 = solve([(6, 48), (6, -52)], heads=[np.pi/2, -np.pi/2]); print('(1)', s1[:3])
s3 = solve([(10, 55), (40, -35), (-30, -25)]); print('(3)', s3[:3])
# 2回だけでは不定：別の初期値で別の解（どちらも残差 0）
a = solve([(10, 55), (40, -35)], x0=(0, 0, 40)); b = solve([(10, 55), (40, -35)], x0=(60, 30, 60))
print('2回の解', a[:3], b[:3]); assert np.linalg.norm(a[:2] - b[:2]) > 1
avg = np.mean([(10, 55), (40, -35), (-30, -25)], axis=0); dev = np.linalg.norm(avg - s3[:2])
# 120° ずつの機首なら平均で正しく求まる
e = [np.array([np.cos(t), np.sin(t)]) for t in (0.3, 0.3 + 2*np.pi/3, 0.3 + 4*np.pi/3)]
assert np.allclose(np.mean([s3[:2] + 50*x for x in e], axis=0), s3[:2])
check(__file__, [('1', 'w_x', s1[0]), ('1', 'w_y', s1[1]), ('1', 'u', abs(s1[2])),
                 ('3', 'w_x', s3[0]), ('3', 'w_y', s3[1]), ('3', 'u', abs(s3[2])), ('4', 'ずれの大きさ', dev)], tol=1e-2)
