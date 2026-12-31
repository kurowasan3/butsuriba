# PHY-OPT-079：側壁ごしの像（屈折の法則で光線を正確に追跡．水平に近い極限は，鉛直方向の長さを縮めて比べる）
import numpy as np
from scipy.optimize import brentq

n, X, D = 1.20, 36.0, 3.0           # cm．座標：側壁 x=0（液体は x>0），液面 y=0（上向き正）


def out_ray(psi, src):
    """点 src（液中）から，側壁に向かって水平と psi（上向き正）の角で出る光線．液面で反射させて側壁上の点と空気中の傾き α を返す"""
    x0, y0 = src
    y_wall = y0 + x0 * np.tan(psi)
    if y_wall > 0:                                   # 液面に当たる：鏡映した点から出たとみなす
        return out_ray(-psi, (x0, -y0)) if y0 < 0 else None
    a = np.arcsin(n * np.sin(psi))
    return y_wall, a


def image(src, kappa):
    """隣り合う2本の光線の空気中での延長の交点（像）"""
    p1, p2 = -1e-4 * kappa, -1.0001e-4 * kappa
    (y1, a1), (y2, a2) = out_ray(p1, src), out_ray(p2, src)
    # 空気中の光線は x の負の向きに進み，y = y_wall - x tan(a)．逆にのばした2本の交点
    xi = (y1 - y2) / (np.tan(a1) - np.tan(a2))
    return xi, y1 - xi * np.tan(a1)


kap = 1e-4                                            # 鉛直方向を縮める倍率（水平に近い極限）
x1, y1 = image((X, -D * kap), kap)
# 反射による像：P から上向きに出て液面で反射する光線
def image_ref(kappa):
    p1, p2 = 0.2 * kappa, 0.2001 * kappa
    r1, r2 = out_ray(p1, (X, -D * kappa)), out_ray(p2, (X, -D * kappa))
    xi = (r1[0] - r2[0]) / (np.tan(r1[1]) - np.tan(r2[1]))
    return xi, r1[0] - xi * np.tan(r1[1])
x2, y2 = image_ref(kap)
# (3) 目 (-10, -2.0) に届く反射光線を探す
def miss(psi, kappa, eye):
    yw, a = out_ray(psi, (X, -D * kappa))
    return (yw - np.tan(a) * eye[0]) - eye[1] * kappa   # 空気中の光線が目の位置 x=eye[0]（<0）で通る高さ − 目の高さ
eye = (-10.0, -2.0)
p0 = D * kap / X * (1 + 1e-7)                          # これより上向きなら液面で反射する
psi3 = brentq(lambda p: miss(p, kap, eye), p0, 0.5 * kap)
yw3, a3 = out_ray(psi3, (X, -D * kap))
xref = (0 - yw3) / np.tan(psi3)                       # 側壁から液面まで上がる水平距離（反射後の向き -psi を逆に）
# (5) 目の深さ 2.0 のまま遠ざかる：反射光線が側壁の液面より下を通れる最大の距離
def can_see(s):
    try:
        brentq(lambda p: miss(p, kap, (-s, -2.0)), p0, 2.0 * kap)
        return True
    except ValueError:
        return False
lo, hi = 1.0, 60.0
for _ in range(60):
    m = (lo + hi) / 2
    lo, hi = (m, hi) if can_see(m) else (lo, m)
smax = lo
# (4) 全反射の条件：液面への入射角 90°-ψ が臨界角を超える ψ の上限を数値で → sinφ
psic = brentq(lambda p: np.sin(np.pi / 2 - p) - 1 / n, 0, np.pi / 2)
sphi = n * np.sin(psic)
nmin = brentq(lambda m: m * np.sin(brentq(lambda p: np.sin(np.pi / 2 - p) - 1 / m, 0, np.pi / 2)) - 1, 1.01, 3)
print(x1, y1 / kap, x2, y2 / kap, yw3 / kap, xref, smax, sphi, nmin)
assert abs(nmin - np.sqrt(2)) < 1e-9
sig = lambda z, k: float(f'{z:.{k-1}e}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def cond(v):
    m = v['n']; p = brentq(lambda q: np.sin(np.pi / 2 - q) - 1 / m, 0, np.pi / 2); return m * np.sin(p)
check(__file__, [('1', '距離', sig(x1, 2)), ('2', '距離', sig(x2, 2)), ('2', '高さ', sig(y2 / kap, 2)),
                 ('3', '側壁を通る深さ', sig(-yw3 / kap, 2)), ('3', '反射点', sig(xref, 2)),
                 ('4', 'sinφの条件', cond), ('4', '値', sig(sphi, 2)), ('5', '距離', sig(smax, 2))],
      vals=[{'n': 1.25}, {'n': 1.6}], tol=1e-6)
