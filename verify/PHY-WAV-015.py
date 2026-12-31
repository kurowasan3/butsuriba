# PHY-WAV-015 円形の浅瀬のレンズ作用（数値：屈折の法則をベクトルで解いて射線を追う／フェルマーの到達時刻）
import sys, pathlib, math
import numpy as np
from scipy.optimize import brentq, minimize_scalar
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def trace(y, R, k):
    """高さ y の射線（+x 向き）が円（中心 (R,0)）に入る点 P と屈折後の向き d を返す"""
    Px = R - math.sqrt(R * R - y * y); P = np.array([Px, y])
    nrm = (P - np.array([R, 0.0])) / R          # 外向き法線
    u = np.array([1.0, 0.0]); eta = k            # n1/n2 = v2/v1 = k
    cos_i = -u @ nrm
    sin_t2 = eta**2 * (1 - cos_i**2)
    d = eta * u + (eta * cos_i - math.sqrt(1 - sin_t2)) * nrm
    return P, d / np.linalg.norm(d), math.acos(cos_i)

def cross_x(y, R, k):
    P, d, _ = trace(y, R, k)
    return P[0] - P[1] * d[0] / d[1]

sets = [dict(R=1.7, V=2.3, k=0.37, y=1.1, t=0.9), dict(R=0.8, V=1.1, k=0.62, y=0.5, t=1.3)]
for s in sets:
    s['i'] = math.asin(s['y'] / s['R']); s['r'] = math.asin(math.sin(s['i']) / 2)
eps = 1e-4
def small_angle(s):
    yy = eps * s['R']; P, d, _ = trace(yy, s['R'], 0.5)
    return -math.atan2(d[1], d[0]) / yy * s['y']        # y/R の1次の係数 × 実際の y
# (2) フェルマー：O を通る時間と P を通る時間（y を小さくして差が y^4 で消えること）
def t_via(yy, R, V):
    Px = R - math.sqrt(R * R - yy * yy)
    return Px / V + math.hypot(2 * R - Px, yy) / (V / 2)
R0, V0 = 1.0, 1.0
d1 = t_via(1e-2, R0, V0) - 4 * R0 / V0; d2 = t_via(2e-2, R0, V0) - 4 * R0 / V0
print('時刻の差', d1, d2, '比', d2 / d1); assert abs(d2 / d1 - 16) < 0.1   # y^4 の差（2次まではゼロ）
# 時刻 t の波面：F から ρ の円上の点に、浅瀬の中の波が時刻 t に着いていること（O から入る波と P から入る波で確かめる）
def wavefront_radius(s):
    R, V, t = s['R'], s['V'], s['t']; yy = 1e-4 * R
    Px = R - math.sqrt(R * R - yy * yy); PF = math.hypot(2 * R - Px, yy)
    return PF - (t - Px / V) * (V / 2)        # P から入った波が時刻 t にいる点と F の距離
# (4) 有限の y で X<2R、y が大きいほど手前
Xs = [cross_x(R0 * math.sin(a), R0, 0.5) for a in np.linspace(0.05, 1.5, 30)]
assert all(x < 2 * R0 for x in Xs) and all(np.diff(Xs) < 0)
r_lt = all(math.asin(math.sin(a) / 2) < a / 2 for a in np.linspace(1e-3, math.pi / 2 - 1e-3, 200)); assert r_lt
check(__file__, [
    ('1', 'sin(i)', lambda s: math.sin(trace(s['y'], s['R'], 0.5)[2])),
    ('1', 'x 軸となす角', small_angle),
    ('1', 'x_F', lambda s: cross_x(eps * s['R'], s['R'], 0.5)),
    ('2', 'F への到達時刻', lambda s: t_via(eps * s['R'], s['R'], s['V'])),
    ('2', 'ρ', wavefront_radius),
    ('3', 'x_F', lambda s: cross_x(eps * s['R'], s['R'], s['k'])),
    ('4', 'X', lambda s: cross_x(s['y'], s['R'], 0.5)),
], vals=sets, tol=1e-6)
