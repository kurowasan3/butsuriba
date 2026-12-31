# PHY-FEQ-027 浮かぶ丸太：沈んだ部分（円の弓形）の浮力と浮心を数値で求め，O のまわりの力のモーメントの和が 0 になる回転角を探す
import sys, pathlib, math
import numpy as np
from scipy.optimize import brentq
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def buoy(R, depth, n=4000):
    """水面が O から下に depth の所（-R<depth<R）にあるとき，沈んだ部分の断面積と浮心（O 基準）"""
    ys = np.linspace(-R, -depth, n); w = 2 * np.sqrt(np.maximum(R * R - ys * ys, 0))
    A = np.trapezoid(w, ys); yc = np.trapezoid(w * ys, ys) / A
    return A, 0.0, yc   # 左右対称：浮心の x は 0（O の真下）

def torque(phi, M, m0, m, al, R=1.0, rho=2.0, g=1.0):
    """丸太が物体の側（時計回り）へ phi 回転したときの O のまわりのモーメント（時計回り正）"""
    W = (M + m0 + m) * g
    depth = brentq(lambda d: rho * g * buoy(R, d)[0] - W, -R + 1e-9, R - 1e-9)   # 浮力 = 重さ
    A, xb, yb = buoy(R, depth)
    pts = [(M, 0.0, 0.0), (m0, -R * math.sin(phi), -R * math.cos(phi)), (m, R * math.sin(al + phi), R * math.cos(al + phi))]
    tq = sum(mm * g * x for mm, x, y in pts)              # 重力：x>0 なら時計回り
    tq += -rho * g * A * xb                               # 浮力（上向き）：x>0 なら反時計回り
    return tq

def phi_eq(m0, m, al, M=2.0):
    return brentq(lambda p: torque(p, M, m0, m, al), 1e-6, math.pi - al - 1e-6)

# (2) 安定：物体が真上，小さく回したときのモーメントの向き（M を変えても同じ）
def stable(m0, m, M):
    return torque(1e-3, M, m0, m, 0.0) < 0         # 回した向きと逆のモーメント → 安定
for M in (0.5, 2.0, 2.8):
    assert stable(1.0, 0.8, M) and not stable(1.0, 1.2, M)
vals = [{'M': 2.0, 'm_0': 1.0, 'm': 0.4, 'R': 1.3, 'α': 1.0}, {'M': 1.0, 'm_0': 0.7, 'm': 0.5, 'R': 0.8, 'α': 2.0}]
yg = lambda s: (s['m'] - s['m_0']) * s['R'] / (s['M'] + s['m_0'] + s['m'])
check(__file__, [
    ('2', 'y_G', yg),
    ('3', 'tanφ', lambda s: math.tan(phi_eq(s['m_0'], s['m'], s['α'], M=s['M']))),
    ('3', 'φ', math.degrees(phi_eq(2.0, 1.0, math.radians(60)))),
], vals=vals, tol=1e-6)
