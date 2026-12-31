# 音を出す飛行機：実際に音を出す位置・届く時刻・届く向きを座標で計算し（遠方近似を使わず R を大きくして），間隔と見かけの角速度を求める
import numpy as np
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def observe(v, V, T, phi, R, n=2):
    # O を原点，D の最初の位置を O から距離 R，D→O と速度のなす角 phi
    D0 = np.array([-R, 0.0]); vel = v*np.array([np.cos(phi), np.sin(phi)])
    tk = np.arange(n)*T; pos = D0 + np.outer(tk, vel)
    arr = tk + np.linalg.norm(pos, axis=1)/V
    ang = np.arctan2(pos[:, 1], pos[:, 0])
    return arr, ang
def T1(v, V, T, phi, R=1e7):
    a, _ = observe(v, V, T, phi, R); return a[1] - a[0]
def omega(v, V, T, phi, R):
    Rb = R*1e5; a, g = observe(v, V, T*1e-3, phi, Rb)   # 遠方・短い間隔の極限で角速度を求め，R に直す
    return abs(g[1] - g[0])/(a[1] - a[0])*Rb/R
# (3) 逆問題：観測値から v, phi を数値で解く
V, T, R, T1o, wo = 340.0, 0.50, 850.0, 0.40, 0.075
from scipy.optimize import fsolve
sol = fsolve(lambda x: [T1(x[0], V, T, x[1])/T - T1o/T, omega(x[0], V, T, x[1], R) - wo], [60, 0.5])
print('v, cosphi', sol[0], np.cos(sol[1]))
# (4) v=2V：順序が逆になる範囲の境目
b = brentq(lambda p: T1(2*V, V, T, p), 0.1, 1.5); print('境目 φ(deg)', np.degrees(b))
assert abs(np.degrees(b) - 60) < 1e-3 and T1(2*V, V, T, 0.5) < 0 and T1(2*V, V, T, 1.2) > 0
sets = [{'T': 0.7, 'v': 120, 'V': 340, 'φ': 0.6, 'R': 900}, {'T': 1.3, 'v': 30, 'V': 50, 'φ': 2.0, 'R': 400}]
check(__file__, [('1', 'T_1', lambda s: T1(s['v'], s['V'], s['T'], s['φ'])),
                 ('2', 'ω', lambda s: omega(s['v'], s['V'], s['T'], s['φ'], s['R'])),
                 ('3', 'v', sol[0]), ('3', 'cosφ', np.cos(sol[1]))], vals=sets, tol=1e-4)
