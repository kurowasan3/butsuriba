# PHY-RIG-033：台車の各部（前輪・後輪・車体）を別々の物体として力のつり合いの連立方程式を解く（座標で直接，角 β の式を使わない）
import numpy as np
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def solve(M, g, L, d, Y, r, h):
    # 座標：前の車軸 (0, r)，進む向きは −x（左）。段差の角 C=(−sqrt(r²−(r−h)²), h)，後ろの接点 (L, 0)，重心 (d, ?)，取っ手 (L+0.3, Y)
    C = np.array([-np.sqrt(r*r - (r-h)**2), h]); Af = np.array([0, r]); Ar = np.array([L, r]); Pr = np.array([L, 0])
    # 未知数：角からの力 (Cx,Cy)，床から後輪 (Rx,Ry)，前の車軸が車輪に及ぼす力 (Fx,Fy)，後ろ (Gx,Gy)，押す力 F
    # 前輪（質量0）：C の力 + 車軸からの力 = 0，車軸のまわりのモーメント = 0
    # 後輪：同様。車体：−(車軸からの力) + 重力 + 押す力(−F,0) = 0，モーメント = 0
    def mom(p, o, fx, fy): return (p[0]-o[0])*fy - (p[1]-o[1])*fx
    rows, rhs = [], []
    def eq(c, v): rows.append(c); rhs.append(v)
    z = lambda: np.zeros(9)
    c = z(); c[0] = 1; c[4] = 1; eq(c, 0)
    c = z(); c[1] = 1; c[5] = 1; eq(c, 0)
    c = z(); c[0] = mom(C, Af, 1, 0); c[1] = mom(C, Af, 0, 1); eq(c, 0)
    c = z(); c[2] = 1; c[6] = 1; eq(c, 0)
    c = z(); c[3] = 1; c[7] = 1; eq(c, 0)
    c = z(); c[2] = mom(Pr, Ar, 1, 0); c[3] = mom(Pr, Ar, 0, 1); eq(c, 0)
    Hd = np.array([L + 0.3, Y]); Gp = np.array([d, r + 0.17])
    c = z(); c[4] = -1; c[6] = -1; c[8] = -1; eq(c, 0)                       # 車体 x：押す力は −x 向き
    c = z(); c[5] = -1; c[7] = -1; eq(c, M*g)
    o = np.zeros(2)
    c = z(); c[4] = -mom(Af, o, 1, 0); c[5] = -mom(Af, o, 0, 1); c[6] = -mom(Ar, o, 1, 0); c[7] = -mom(Ar, o, 0, 1); c[8] = mom(Hd, o, -1, 0)
    eq(c, -mom(Gp, o, 0, -M*g))
    x = np.linalg.solve(np.array(rows), np.array(rhs))
    assert abs(x[2]) < 1e-9                                                   # 後輪に水平の力ははたらかない
    return x[8], x[3]                                                         # F, 後輪の垂直抗力
def beta(v): return np.arccos((v['r'] - v['h'])/v['r'])
V = [dict(M=12.0, g=9.8, L=0.6, d=0.25, Y=0.35, r=0.1, h=0.015), dict(M=30.0, g=9.8, L=0.9, d=0.5, Y=0.6, r=0.12, h=0.03)]
for v in V: v['β'] = beta(v)
def hmax(v):
    from scipy.optimize import brentq
    f = lambda h: solve(v['M'], v['g'], v['L'], v['d'], v['Y'], v['r'], h)[1]
    hs = np.linspace(1e-6, v['r']*0.999, 2000); k = next(i for i in range(len(hs)-1) if f(hs[i+1]) < 0)   # 最初に N<0 になるところ
    return brentq(f, hs[k], hs[k+1])
h0 = hmax(dict(M=1, g=9.8, L=0.6, d=0.30, Y=0.50, r=0.10))*100
F4, N4 = solve(1.0, 1.0, 0.6, 0.3, 0.3, 0.1, 0.02)
print('h_max =', h0, 'cm  F =', F4, ' N =', N4)
check(__file__, [
    ('2', 'F', lambda v: solve(v['M'], v['g'], v['L'], v['d'], v['Y'], v['r'], v['h'])[0]),
    ('3', 'h_max', hmax), ('3', 'h_maxの値', float(f'{h0:.2g}')),
    ('4', 'F', lambda v: F4*v['M']*v['g']), ('4', 'N', lambda v: N4*v['M']*v['g']),
], vals=V, tol=1e-6)
