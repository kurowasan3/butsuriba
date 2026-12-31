# PHY-NEW-023 氷の上の車：並進の運動方程式・鉛直のつり合い・重心のまわりのモーメントを連立1次方程式として数値で解く
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def forces(m, g, a, L, c, h):
    # 未知数 N_r, N_f, f（路面の水平力の合計, 前向き正）：f = m a, N_r + N_f = m g, 重心まわり（前を持ち上げる向き正）
    A = np.array([[0, 0, 1], [1, 1, 0], [-c, L - c, h]], float)
    return np.linalg.solve(A, [m * a, m * g, 0])

def a_max(mu, g, L, c, h, drive, sign=+1):
    """drive='r','f','4'。sign=+1 加速，−1 減速（ブレーキ）。駆動・制動する車輪の μN と摩擦力が等しくなる a を二分法で"""
    def excess(a):
        Nr, Nf, f = forces(1.0, g, sign * a, L, c, h)
        lim = {'r': mu * Nr, 'f': mu * Nf, '4': mu * (Nr + Nf)}[drive]
        return abs(f) - lim
    lo, hi = 0.0, 10 * g
    for _ in range(200):
        mid = (lo + hi) / 2
        if excess(mid) < 0: lo = mid
        else: hi = mid
    return lo

num = dict(mu=0.10, g=9.8, L=2.5, c=1.25, h=0.50)
aR, aF, a4 = (a_max(drive=d, **num) for d in 'rf4')
# (4) 時間を刻んで走らせる
dt = 1e-4; t = 0; x4 = xR = v4 = vR = 0.0
while x4 < 100:
    v4 += a4 * dt; vR += aR * dt; x4 += v4 * dt; xR += vR * dt; t += dt
gap = x4 - xR
print(aR, aF, a4, gap)
V = [{'m': 1.3, 'g': 9.8, 'a': 0.7, 'L': 2.4, 'c': 1.0, 'h': 0.6, 'μ': 0.2}, {'m': 2.0, 'g': 9.8, 'a': 0.3, 'L': 3.0, 'c': 1.8, 'h': 0.4, 'μ': 0.1}]
k = lambda s: dict(mu=s['μ'], g=s['g'], L=s['L'], c=s['c'], h=s['h'])
check(__file__, [
    ('1', 'N_r', lambda s: forces(s['m'], s['g'], s['a'], s['L'], s['c'], s['h'])[0]),
    ('1', 'N_f', lambda s: forces(s['m'], s['g'], s['a'], s['L'], s['c'], s['h'])[1]),
    ('2', 'a_R', lambda s: a_max(drive='r', **k(s))), ('2', 'a_R の値', round(aR, 2)),
    ('3', 'a_F', lambda s: a_max(drive='f', **k(s))), ('3', 'a_4', lambda s: a_max(drive='4', **k(s))),
    ('3', 'a_F の値', round(aF, 2)), ('3', 'a_4 の値', round(a4, 2)),
    ('4', '差', round(gap)),
    ('5', '後輪だけ', lambda s: a_max(drive='r', sign=-1, **k(s))), ('5', '前輪だけ', lambda s: a_max(drive='f', sign=-1, **k(s))),
], vals=V, tol=1e-6)
