# PHY-WAV-011 地震波の屈折法（数値：境界面上の入る点・出る点を動かして所要時間を最小にする＝フェルマーの原理）
import sys, pathlib, math
import numpy as np
from scipy.optimize import minimize, brentq
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def head_time(xs, xr, H, v1, v2, dl=0.0):
    """震源 (xs,0)・地震計 (xr,0)。境界面の深さ H + x tan(dl)。下る点 a・上る点 b（境界面上の x 座標）で最小化"""
    depth = lambda x: H + x * math.tan(dl)
    def T(z):
        a, b = z
        return (math.hypot(a - xs, depth(a)) + math.hypot(xr - b, depth(b))) / v1 + abs(b - a) / math.cos(dl) / v2
    s = np.sign(xr - xs)
    best = min((minimize(T, [xs + s * f * abs(xr - xs), xr - s * f * abs(xr - xs)], method='Nelder-Mead',
                         options=dict(xatol=1e-12, fatol=1e-14, maxiter=20000)) for f in (0.1, 0.3)), key=lambda r: r.fun)
    a, b = best.x
    assert (b - a) * s > 0, '境界面に沿う区間がない'
    head_time.down_sin = abs(a - xs) / math.hypot(a - xs, depth(a))   # 下る波が鉛直となす角の sin
    return best.fun

sets = []
for (H, v1, v2) in [(1.3, 2.0, 3.1), (0.7, 1.1, 4.0)]:
    ic = math.asin(v1 / v2)
    sets.append(dict(H=H, v_1=v1, v_2=v2, x=6.0, i_c=ic))
# (1) 届き始める距離：境界面に沿う区間が 0 になる x を、二分法で数値に（最小化の結果の区間長）
def onset(H, v1, v2):
    def seg(xr):
        depth = lambda x: H
        T = lambda z: (math.hypot(z[0], H) + math.hypot(xr - z[1], H)) / v1 + (z[1] - z[0]) / v2
        r = minimize(T, [xr * .3, xr * .7], method='Nelder-Mead', options=dict(xatol=1e-12, fatol=1e-15, maxiter=20000))
        return r.x[1] - r.x[0]
    # 臨界角の道筋で区間長は x - 2H tan(ic) と線形 → 2点から外挿
    x1, x2 = 10 * H, 20 * H
    s1, s2 = seg(x1), seg(x2)
    return x1 - s1 * (x2 - x1) / (s2 - s1)
xc = lambda s: brentq(lambda x: x / s['v_1'] - head_time(0, x, s['H'], s['v_1'], s['v_2']), 2 * s['H'] * math.tan(s['i_c']) + 1e-6, 100 * s['H'])
# (3) 数値：直接波と屈折波の式から H を出し、x=120 km で入れかわることを確認
H3 = brentq(lambda H: head_time(0, 200.0, H, 4.8, 8.0) - (200 / 8.0 + 10), 1, 100)
xc3 = brentq(lambda x: x / 4.8 - head_time(0, x, H3, 4.8, 8.0), 50, 300)
print('H =', H3, ' x_c =', xc3); assert abs(xc3 - 120) < 1e-4
# (4) 傾いた境界面：O から +x の側、Q から -x の側の見かけの速さ
dsets = []
for (H, v1, v2, dl) in [(1.0, 2.0, 3.0, 0.12), (0.6, 1.5, 4.2, 0.2)]:
    ic = math.asin(v1 / v2)
    xa, xb = 8.0, 12.0
    vd = (xb - xa) / (head_time(0, xb, H, v1, v2, dl) - head_time(0, xa, H, v1, v2, dl))
    Q = 30.0
    vu = (xb - xa) / (head_time(Q, xa, H, v1, v2, dl) - head_time(Q, xb, H, v1, v2, dl))
    dsets.append(dict(H=H, v_1=v1, v_2=v2, i_c=ic, δ=dl, v_d=vd, v_u=vu, x=6.0))
    print('v_d, v_u =', vd, vu)
# (5) δ を i_c に近づけると Q からの見かけの速さが大きくなる
H, v1, v2 = 1.0, 1.0, 3.0; ic = math.asin(v1 / v2)
vus = []
for dl in (ic - 0.2, ic - 0.05, ic - 0.01):
    vus.append(4.0 / (head_time(30, 8, H, v1, v2, dl) - head_time(30, 12, H, v1, v2, dl)))
    assert abs(vus[-1] - v1 / math.sin(ic - dl)) < 1e-5 * vus[-1]
print('v_u →', vus); assert all(d['v_d'] < d['v_2'] < d['v_u'] for d in dsets)
for d in sets:                     # 水平な境界面（δ=0）でも (4) の見かけの速さを同じ方法で
    d['δ'] = 0.0
    d['v_d'] = 4.0 / (head_time(0, 12 * d['H'] + 4, d['H'], d['v_1'], d['v_2']) - head_time(0, 12 * d['H'], d['H'], d['v_1'], d['v_2']))
    d['v_u'] = 4.0 / (head_time(40 * d['H'], 12 * d['H'], d['H'], d['v_1'], d['v_2']) - head_time(40 * d['H'], 12 * d['H'] + 4, d['H'], d['v_1'], d['v_2']))
# (1)(2) は水平な境界面の式なので、どの組でも δ=0 として数値で求める
check(__file__, [
    ('1', 'sin(i_c)', lambda s: (head_time(0, 10 * s['H'], s['H'], s['v_1'], s['v_2']), head_time.down_sin)[1]),
    ('1', 't', lambda s: head_time(0, s['x'], s['H'], s['v_1'], s['v_2'])),
    ('1', '届き始める x', lambda s: onset(s['H'], s['v_1'], s['v_2'])),
    ('2', 'x_c', lambda s: xc(s)),
    ('3', 'H', H3),
    ('4', 'v_d', lambda s: s['v_d']),
    ('4', 'v_u', lambda s: s['v_u']),
    ('4', 'v_2', lambda s: s['v_2']),
], vals=sets + dsets, tol=2e-6)
