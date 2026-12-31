# PHY-OPT-091：凸面鏡のドアミラー（球面での反射を正確に計算し，小さい物体で近軸の結果と比べる）
import numpy as np, sympy as sp
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
# 座標：鏡の頂点を原点，光軸を x 軸，物体側を x>0。凸面鏡の曲率の中心は (-R, 0)
def reflect(P, d, R):
    C = np.array([-R, 0.0]); d = d / np.linalg.norm(d)
    # P + t d が球 |X-C|=R と交わる（物体側の近い交点）
    b = np.dot(P - C, d); cc = np.dot(P - C, P - C) - R * R
    t = -b - np.sqrt(b * b - cc); Q = P + t * d
    nrm = (Q - C) / R; r = d - 2 * np.dot(d, nrm) * nrm
    return Q, r
def image(x, h, R):
    P = np.array([x, h]); pts = []
    for yy in (0.3 * h, -0.2 * h):                       # 鏡面上のねらう高さを変えた2本
        Q, r = reflect(P, np.array([-x, yy - h]), R); pts.append((Q, r))
    (Q1, r1), (Q2, r2) = pts
    A = np.array([r1, -r2]).T; tt = np.linalg.solve(A, Q2 - Q1)
    return Q1 + tt[0] * r1                                 # 逆にのばした交点（t<0 なら鏡の後方）
def seen_angle(x, s, h, R):
    # B の上端から出て鏡で反射し，目 (s,0) に届く光線を探す
    P = np.array([x, h]); E = np.array([s, 0.0])
    def miss(yy):
        Q, r = reflect(P, np.array([-x, yy - h]), R)
        return Q[1] + (E[0] - Q[0]) / r[0] * r[1] - E[1]
    yy = brentq(miss, -abs(h) * 5, abs(h) * 5); Q, r = reflect(P, np.array([-x, yy - h]), R)
    return np.arctan2(Q[1], s - Q[0])
xs, Rs, hs, ss, cs = sp.symbols('x R h s c', positive=True)
k = 1e-5
fb = lambda v: -image(float(v[xs]), k, float(v[Rs]))[0]
fh = lambda v: image(float(v[xs]), k, float(v[Rs]))[1] / k * float(v[hs])
fth = lambda v: seen_angle(float(v[xs]), float(v[ss]), k, float(v[Rs])) / k * float(v[hs])
fX = lambda v: float(v[hs]) / fth(v) - float(v[ss])
def phi(v, R):
    c = float(v[cs]) * 1e-4; s = float(v[ss])        # 小さい縁の高さで近軸
    Q, r = reflect(np.array([s, 0.0]), np.array([-s, c]), R)   # 目から縁へ（光の逆進）
    return abs(np.arctan2(r[1], r[0])) / 1e-4
fpl = lambda v: phi(v, 1e9); fcv = lambda v: phi(v, float(v[Rs]))
vals = [{xs: 9.0, Rs: 1.3, hs: 1.2, ss: 0.6, cs: 0.08}, {xs: 4.1, Rs: 2.2, hs: 0.7, ss: 0.9, cs: 0.05}]
check(__file__, [('1', 'b', fb), ('1', '像の高さ', fh), ('2', 'θ', fth), ('3', 'X', fX), ('4', '平面鏡', fpl), ('4', '凸面鏡', fcv)], vals=vals, tol=1e-3,
      skip={k_: '下で照合' for k_ in [('3', '比'), ('4', '平面鏡の値'), ('4', '凸面鏡の値')]})
v0 = {xs: 10.0, Rs: 1.4, hs: 1.0, ss: 0.70, cs: 0.070}
ratios = [fX({**v0, xs: xx}) / xx for xx in (3.0, 10.0, 30.0)]
assert max(ratios) - min(ratios) < 1e-3                 # 比は x によらない
check(__file__, [('3', '比', ratios[1]), ('4', '平面鏡の値', fpl(v0)), ('4', '凸面鏡の値', fcv(v0))], vals={}, tol=2e-3,
      skip={k_: '上で照合' for k_ in [('1', 'b'), ('1', '像の高さ'), ('2', 'θ'), ('3', 'X'), ('4', '平面鏡'), ('4', '凸面鏡')]})
