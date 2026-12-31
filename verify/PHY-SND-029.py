# PHY-SND-029 弾丸のクラック：弾道上の点から出た音の到着時刻を数値で最小化し，到着点・方向・境界角を直接求める
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np
from scipy.optimize import minimize_scalar, brentq
from anscheck import check

def t_of(s, D, d, v, V):
    return s / v + np.hypot(D - s, d) / V

def crack(D, d, v, V):
    r = minimize_scalar(lambda s: t_of(s, D, d, v, V), bounds=(0.0, D + 10 * d), method='bounded', options={'xatol': 1e-10})
    return r.x, r.fun

sets = [dict(D=120.0, d=50.0, M=2.6, v=884.0), dict(D=300.0, d=37.0, M=1.7, v=578.0)]
check(__file__, [('1', 's_c', lambda s: crack(s['D'], s['d'], s['v'], s['v'] / s['M'])[0]),
                 ('1', 't_c', lambda s: crack(s['D'], s['d'], s['v'], s['v'] / s['M'])[1]),
                 ('3', 'cosψ', lambda s: (lambda sc: (s['D'] - sc) / np.hypot(s['D'] - sc, s['d']))(crack(s['D'], s['d'], s['v'], s['v'] / s['M'])[0]))],
      vals=sets, tol=1e-6, skip={('2', 't_c'): '下で照合', ('2', '発射音'): '下で照合', ('2', '差'): '下で照合', ('4', 'cosφ_0'): '下で照合'})
V, v, D, d = 340.0, 884.0, 120.0, 50.0
sc, tc = crack(D, d, v, V)
tm = np.hypot(D, d) / V
# (4) 境界：P を A から距離 R の円上で動かし，最小点が s=0 に達する角を探す
def sc_at(phi, R=100.0):
    return crack(R * np.cos(phi), R * np.sin(phi), v, V)[0] - 1e-6
phi0 = brentq(sc_at, 0.2, 1.5)
check(__file__, [('2', 't_c', tc), ('2', '発射音', tm), ('2', '差', tm - tc), ('4', 'cosφ_0', np.cos(phi0))], vals={}, tol=5e-4,
      skip={('1', 's_c'): '上で照合', ('1', 't_c'): '上で照合', ('3', 'cosψ'): '上で照合'})
