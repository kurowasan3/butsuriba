# PHY-WAV-009 流れのある川でのパルスの往復時間（数値：波面の円を流れで運んで到達時刻を根で求める）
import sys, pathlib, math
import numpy as np
from scipy.optimize import brentq
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def arrive(src, dst, c, V):
    """src を時刻 0 に出た波面（中心 src+(Vt,0)、半径 ct）が dst を通る時刻"""
    g = lambda t: math.hypot(dst[0] - src[0] - V * t, dst[1] - src[1]) - c * t
    return brentq(g, 1e-12, 1e6, xtol=1e-15, rtol=1e-15)

def times(L, c, V):
    A, B, C = (0, 0), (L, 0), (0, L)
    return arrive(A, B, c, V), arrive(B, A, c, V), arrive(A, C, c, V)

def sina(L, c, V):
    t3 = times(L, c, V)[2]
    # 地面に対する速度 (0, L/t3)、水に対する速度 = それ − (V,0)
    w = np.array([-V, L / t3]); w /= np.linalg.norm(w)
    return -w[0]

def float_freq(L, c, V, f):
    """A が周期 1/f で山を出す。x=L/2 から流される浮きが山に出会う時刻の間隔"""
    hits = []
    for n in range(40, 44):
        te = n / f
        # 浮きの位置 L/2 + V t（t=0 で L/2）。山の位置 (c+V)(t-te)
        hits.append(brentq(lambda t: (c + V) * (t - te) - (L / 2 + V * t), te, te + 1e6))
    return 1 / np.mean(np.diff(hits))

def fixed_wavelength(c, V, f):
    # 固定点での隣り合う山の位置の差（同じ時刻）
    t = 100.0
    return (c + V) * (t - 0) - (c + V) * (t - 1 / f)

sets = []
for (L, c, V, f) in [(3.7, 2.3, 0.9, 1.7), (1.3, 5.1, 3.2, 0.6), (2.0, 1.0, 0.05, 2.2)]:
    t1, t2, t3 = times(L, c, V)
    sets.append(dict(L=L, c=c, V=V, f=f, t_1=t1, t_2=t2))
T = lambda s: times(s['L'], s['c'], s['V'])
# (3) 数値
L3, t13, t23 = 72.0, 8.0, 18.0
from scipy.optimize import fsolve
c3, V3 = fsolve(lambda z: [arrive((0, 0), (L3, 0), z[0], z[1]) - t13, arrive((L3, 0), (0, 0), z[0], z[1]) - t23], [5, 1], xtol=1e-12)
t33 = arrive((0, 0), (0, L3), c3, V3)
print('c,V,t3 =', c3, V3, t33)
# (5) 近似：V を小さくして T1-T2 の比が 1 に近づくこと
for eps in (1e-2, 1e-3):
    L, c, V = 1.0, 1.0, eps
    a, b, d = times(L, c, V)
    r = ((a + b) - 2 * d) / (L * V**2 / c**3)
    print('eps', eps, '(T1-T2)/(LV^2/c^3) =', r)
    assert abs(r - 1) < 3 * eps**2 + 1e-6
check(__file__, [
    ('1', 't_1', lambda s: T(s)[0]), ('1', 't_2', lambda s: T(s)[1]),
    ('1', 'c', lambda s: s['c']), ('1', 'V', lambda s: s['V']),
    ('2', 'sin(α)', lambda s: sina(s['L'], s['c'], s['V'])),
    ('2', 't_3（L, c, V で）', lambda s: T(s)[2]), ('2', 't_3（t_1, t_2 で）', lambda s: T(s)[2]),
    ('3', 'c', c3), ('3', 'V', V3), ('3', 't_3', t33),
    ('4', '固定した観測器が測る振動数', lambda s: s['f']),
    ('4', 'λ_1', lambda s: fixed_wavelength(s['c'], s['V'], s['f'])),
    ("4", "f'", lambda s: float_freq(s['L'], s['c'], s['V'], s['f'])),
    ('5', 'T_1/T_2', lambda s: (T(s)[0] + T(s)[1]) / (2 * T(s)[2])),
], vals=sets, tol=1e-7,
   skip={('5', 'T_1-T_2'): '近似式。上の eps のループで、V→0 で (T_1+T_2 の差)/(L V^2/c^3)→1 を確かめた'})
