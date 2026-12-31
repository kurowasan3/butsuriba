# 氷床の年層：積雪率の歴史 a(t) を与えて，年ごとに積もった層の面を dz/dt=-a(t) z/H で数値積分し，現在の年層の厚さ・年代を直接測る
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def z_now(tau, afun, H, tnow):
    # 時刻 tau に表面で積もった面の現在の高さ
    if tau >= tnow: return H
    s = solve_ivp(lambda t, z: [-afun(t)*z[0]/H], (tau, tnow), [H], rtol=1e-12, atol=1e-12)
    return s.y[0, -1]
def layer(tau, afun, H, tnow, d=1e-3):
    # 時刻 tau に積もった1年分の層の厚さ（短い間隔 d の面の差から）
    return (z_now(tau + d, afun, H, tnow) - z_now(tau, afun, H, tnow))/d
# (1) 一般：積もったときの率 a_0，その後別の率 a' でしばらく沈み，高さ z に来た層の厚さ
def lam_general(a0, z, H, ap=None):
    ap = ap or 1.7*a0
    t = H/ap*np.log(H/z)                               # その後の率 ap で z まで沈む時間
    afun = lambda tt: a0 if tt < 2.0 else ap
    tau = 0.0
    # tau=0 から 0.5 まで a0，その後 ap。表面からの沈みは 0.5 までが a0 なので，終わりの時刻を数値で合わせる
    tend = brentq(lambda T: z_now(tau, afun, H, T) - z, 0.1, 50*t + 10)
    return layer(tau, afun, H, tend, d=1.0)
# 数値の場面：H=2400, 境目の前 a1=0.10，後 a2=0.20，境目は現在から t_b 年前
H, a1, a2 = 2400.0, 0.10, 0.20
tb = H/a2*np.log(2)
afun = lambda t: a1 if t < -tb else a2
def depth_of(tau): return H - z_now(tau, afun, H, 0.0)
# 深さ 600 m の層の厚さ
tau600 = brentq(lambda tau: depth_of(tau) - 600, -tb, -1)
lam600 = layer(tau600, afun, H, 0.0); print('λ(600m)', lam600)
a2_est = lam600*H/(H - 600)
above = layer(-tb + 0.5, afun, H, 0.0); below = layer(-tb - 1.5, afun, H, 0.0)
print('境目 深さ', depth_of(-tb), '上', above, '下', below)
assert abs(depth_of(-tb) - 1200) < 1e-3 and abs(above - 0.10) < 1e-3 and abs(below - 0.050) < 1e-3
a1_est = below*H/1200
# 年代：深さ 1200 m の面が積もった時刻（層を数える：年層の厚さの逆数の積分）
from scipy.integrate import quad
nlayers = quad(lambda z: 1/(a2*z/H), 1200, H)[0]; print('年数', tb, nlayers)
sets = [{'a_0': 0.3, 'z': 700.0, 'H': 1000.0}, {'a_0': 0.05, 'z': 300.0, 'H': 2000.0}]
check(__file__, [('1', 'λ', lambda s: lam_general(s['a_0'], s['z'], s['H'])),
                 ('2', 'a_2', a2_est), ('3', 'a_1', a1_est), ('3', 'a_1/a_2', a1_est/a2_est),
                 ('4', 't', nlayers)], vals=sets, tol=5e-3)
