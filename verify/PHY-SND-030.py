# PHY-SND-030 平行な壁の前の直接音と反射音：到着時刻から各音の「出した時刻」を数値で逆算し，位相（波の数）の差でうなりの振動数と回数を求める
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np
from scipy.optimize import brentq
from anscheck import check

def emit_time(t, yoff, v, V):
    # 時刻 t に O(0,0) に届く音を出した時刻（音源は (v te, yoff)）
    return brentq(lambda te: te + np.hypot(v * te, yoff) / V - t, -1e6, t)

def freq(t, yoff, v, V, f0, h=1e-6):
    return f0 * (emit_time(t + h, yoff, v, V) - emit_time(t - h, yoff, v, V)) / (2 * h)

sets = [dict(f_0=680.0, V=340.0, v=20.0, b=5.0, x=-30.0), dict(f_0=300.0, V=330.0, v=45.0, b=12.0, x=-7.0)]
def f_dir(s):
    t = s['x'] / s['v'] + abs(s['x']) / s['V']
    return freq(t, 1e-9, s['v'], s['V'], s['f_0'])
def f_ref(s):
    t = s['x'] / s['v'] + np.hypot(s['x'], 2 * s['b']) / s['V']
    return freq(t, 2 * s['b'], s['v'], s['V'], s['f_0'])
def x2(s):
    return s['v'] * emit_time(0.0, 2 * s['b'], s['v'], s['V'])
def beat(s, side):
    t = side * 1e-5
    return abs(freq(t, 1e-9, s['v'], s['V'], s['f_0'], h=1e-7) - freq(t, 2 * s['b'], s['v'], s['V'], s['f_0'], h=1e-7))
def count(s):
    far = -1e5
    ph = lambda t: s['f_0'] * (emit_time(t, 1e-9, s['v'], s['V']) - emit_time(t, 2 * s['b'], s['v'], s['V']))
    return ph(0.0) - ph(far)
for s in sets:
    assert abs(beat(s, -1) / beat(s, 1) - 1) < 1e-3   # 直前と直後で等しい
check(__file__, [('1', '直接音', f_dir), ('1', '反射音', f_ref), ('2', '位置', x2), ('2', 'うなり', lambda s: beat(s, -1)),
                 ('3', '通過まで', count), ('3', '全体', lambda s: 2 * count(s))], vals=sets, tol=2e-4,
      skip={('4', 'v'): '下で照合', ('4', 'b'): '下で照合'})
# (4) 厳密な式のまま測定値から逆算（近似の答えと 0.5% 以内）
f0, V = 680.0, 340.0
v = brentq(lambda v: beat(dict(f_0=f0, V=V, v=v, b=5.0), -1) - 40.0, 1.0, 100.0)
b = brentq(lambda b: 2 * count(dict(f_0=f0, V=V, v=v, b=b)) - 40.0, 1.0, 20.0)
print('厳密な逆算', v, b)
check(__file__, [('4', 'v', v), ('4', 'b', b)], vals={}, tol=5e-3,
      skip={(p, k): '上で照合' for p, k in [('1', '直接音'), ('1', '反射音'), ('2', '位置'), ('2', 'うなり'), ('3', '通過まで'), ('3', '全体')]})
