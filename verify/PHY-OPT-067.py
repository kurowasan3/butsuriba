# PHY-OPT-067：負の屈折率のプリズム（波数ベクトルの境界に沿う成分の連続から光線を追跡）
import numpy as np


def refr(u, N, n1, n2):
    """u：入射光線の向き，N：第2の媒質に向かう単位法線．波数 k=n u（n<0 なら光線と逆向き）の接線成分が連続，光線は第2の媒質へ進む"""
    un = u @ N; ut = u - un * N
    vt = n1 * ut / n2
    s = vt @ vt
    if s > 1:
        return None
    return vt + np.sqrt(1 - s) * N


def prism(a, n, uin=None):
    N1o = np.array([-np.cos(a / 2), np.sin(a / 2)]); N2o = np.array([np.cos(a / 2), np.sin(a / 2)])   # 頂点が上（y 上向き）
    if uin is None:
        uin = -N1o
    v = refr(uin, -N1o, 1, n)
    if v is None:
        return None
    w = refr(v, N2o, n, 1)
    if w is None:
        return None
    ang = lambda x: np.arctan2(x[1], x[0])
    dev = np.degrees(ang(uin) - ang(w))            # 時計回り（下＝底辺の側）を正
    phi = np.degrees(np.arccos(np.clip(w @ N2o, -1, 1)))
    return dev, phi


d1, phi = prism(np.radians(30), -np.sqrt(2))
d1p, _ = prism(np.radians(30), np.sqrt(2))
# (2) 上限：出られる最大の頂角を二分法
lo, hi = 1.0, 89.0
for _ in range(60):
    m = (lo + hi) / 2
    lo, hi = (m, hi) if prism(np.radians(m), -np.sqrt(2)) else (lo, m)
amax = lo
# (3) 小さい頂角：入射の向きを変えても同じ
ds = [prism(np.radians(2.0), -1.5, np.array([np.cos(np.radians(t)), np.sin(np.radians(t))]))[0] for t in (-1, 0, 1, 2)]
print(d1, phi, d1p, amax, ds)
assert max(ds) - min(ds) < 0.02
d3 = np.mean(ds)
# (5) 頂角 α' を数値で：ガラス 6° と負のプリズムを順に通す（同じ向き）
def two(ap):
    N1o = np.array([-np.cos(np.radians(3)), np.sin(np.radians(3))])
    u = -N1o
    # ガラス
    v = refr(u, -N1o, 1, 1.5); w = refr(v, np.array([np.cos(np.radians(3)), np.sin(np.radians(3))]), 1.5, 1)
    a = np.radians(ap)
    M1 = np.array([-np.cos(a / 2), np.sin(a / 2)]); M2 = np.array([np.cos(a / 2), np.sin(a / 2)])
    x = refr(w, -M1, 1, -1.0); y = refr(x, M2, -1.0, 1)
    return np.degrees(np.arctan2(u[1], u[0]) - np.arctan2(y[1], y[0]))
lo, hi = 0.5, 3.0
for _ in range(60):
    m = (lo + hi) / 2
    lo, hi = (m, hi) if two(m) > 0 else (lo, m)
ap = lo; print('alpha prime', ap)
sig = lambda z, k: float(f'{z:.{k-1}e}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'φ', phi), ('1', 'δ', d1), ('1', 'δ′', d1p), ('2', 'αの上限', amax), ('3', 'δ', sig(d3, 2)), ('5', 'α′', sig(ap, 2))], tol=1e-6)
