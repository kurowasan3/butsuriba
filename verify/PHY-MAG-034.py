# PHY-MAG-034 検算：可動部の両端の導線の位置をベクトルで追い，固定導線の磁場からの力の糸まわりのモーメントを直接計算する
import sys, pathlib, math
import numpy as np, sympy as sp
from scipy.optimize import brentq
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def torque(theta, mu0, I, l, L, r0, Bs=0.0):
    """棒が角 theta 回ったときの，導線間の力と一様磁場 Bs（棒の元の向き x に平行）による z まわりのモーメント"""
    tot = 0.0
    for sgn in (-1, 1):                    # 左端 (sgn=-1, 電流 +z) と右端 (sgn=+1, 電流 -z)
        p = np.array([sgn*L/2*math.cos(theta), sgn*L/2*math.sin(theta)])
        Iz = I if sgn < 0 else -I
        fw = np.array([sgn*L/2, -sgn*r0])  # 固定導線の位置（左端の上，右端の下），電流は -Iz
        rv = p - fw; r = np.linalg.norm(rv)
        # 固定導線（電流 -Iz ẑ）の磁場 B = μ0(-Iz)/(2π r^2) ẑ×rv
        Bf = mu0*(-Iz)/(2*math.pi*r*r)*np.array([-rv[1], rv[0]])
        Btot = Bf + np.array([Bs, 0.0])
        F = Iz*l*np.array([-Btot[1], Btot[0]])   # I l ẑ × B
        tot += p[0]*F[1] - p[1]*F[0]
    return tot
mu0, I, l, L, r0, J, T = 1.3, 0.8, 0.3, 0.9, 0.05, 0.7, 2.2
N0 = torque(0, mu0, I, l, L, r0)
F1 = N0/L
kap = 4*math.pi**2*J/T**2
phi = N0/kap
# (3) 数値
J3, T3, I3, l3, L3, r3 = 5.0e-6, 3.14, 2.5, 0.06, 0.20, 0.010
mu_true = 4*math.pi*1e-7
k3 = 4*math.pi**2*J3/T3**2
phi3 = torque(0, mu_true, I3, l3, L3, r3)/k3
mu_meas = 8*math.pi**3*J3*r3*phi3/(T3**2*I3**2*l3*L3)       # 2 の式が逆算で真の値を返すか
assert abs(mu_meas/mu_true - 1) < 1e-9
k3h = 2.0e-5                                                # π=3.14 として κ = 4J
mu3 = 2*3.14*r3*k3h*0.075/(I3**2*l3*L3)
# (4) 一様磁場ありで電流を反転
Bs_true = 2.0e-6
p1 = torque(0, mu3, I3, l3, L3, r3, Bs_true)/k3h; p2 = torque(0, mu3, -I3, l3, L3, r3, Bs_true)/k3h
assert abs((p1 + p2)/2 - 0.075) < 1e-4 and abs(abs(p1 - p2) - 0.006) < 1e-4, (p1, p2)
Bs_est = k3h*(0.078 - 0.072)/(2*I3*l3*L3)
# (5) 厳密な幾何で θ を求める
th = brentq(lambda t: k3h*t - torque(t, mu3, I3, l3, L3, r3), 1e-6, 0.3)
print('θ exact geometry', th, ' Bs', Bs_est, ' mu3', mu3)
assert abs(th - 0.050) < 1.5e-3
ms, Is, ls, Ls, rs, Js, Ts, ph = sp.symbols('mu_0 I l L r_0 J T phi', positive=True)
check(__file__, [('1', '力', F1), ('1', 'N', N0), ('2', 'μ_0', mu0), ('3', 'μ_0', mu3), ('4', 'B_s', Bs_est),
                 ('5', 'θ', round(th, 3)), ('5', '倍率', round(th, 3)/0.075)],
      vals={ms: mu0, Is: I, ls: l, Ls: L, rs: r0, Js: J, Ts: T, ph: phi}, tol=4e-3)
