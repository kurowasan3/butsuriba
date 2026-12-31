# PHY-OPT-100：水槽の底の点の像（3次元の光線を屈折させ，空気中の2本の光線を逆にのばした最接近点を数値で求める）
import numpy as np, sympy as sp
from scipy.optimize import fsolve
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def ray(H, n, phi, az):
    """P=(0,0,-H) から鉛直と phi，方位 az で出た光線 → 液面の点と空気中の向き"""
    d = np.array([np.sin(phi) * np.cos(az), np.sin(phi) * np.sin(az), np.cos(phi)])
    Q = np.array([0, 0, -H]) + H / d[2] * d
    st = n * np.sin(phi); t = np.array([st * np.cos(az), st * np.sin(az), np.sqrt(1 - st * st)])
    return Q, t
def meet(r1, r2):
    (P1, d1), (P2, d2) = r1, r2
    A = np.array([[d1 @ d1, -d1 @ d2], [d1 @ d2, -d2 @ d2]]); b = np.array([(P2 - P1) @ d1, (P2 - P1) @ d2])
    s1, s2 = np.linalg.solve(A, b); return (P1 + s1 * d1 + P2 + s2 * d2) / 2
def z_pair(H, n, theta, kind):
    phi = np.arcsin(np.sin(theta) / n)
    if kind == 'sag': X = meet(ray(H, n, phi, -0.02), ray(H, n, phi, 0.02))      # 鉛直線のまわりに対称に回した2本（交点は角によらない）
    else: X = meet(ray(H, n, phi - 1e-4, 0), ray(H, n, phi + 1e-4, 0))
    return -X[2], X
H, n, th, ph = sp.symbols('H n θ φ', positive=True)
def vset(Hv, nv, tv): return {H: Hv, n: nv, th: tv, ph: float(np.arcsin(np.sin(tv) / nv))}
vals = [vset(2.3, 1.41, 0.6), vset(0.9, 1.6, 1.0)]
z0 = lambda v: z_pair(float(v[H]), float(v[n]), 1e-4, 'sag')[0]
z1 = lambda v: z_pair(float(v[H]), float(v[n]), float(v[th]), 'sag')[0]
z2 = lambda v: z_pair(float(v[H]), float(v[n]), float(v[th]), 'tan')[0]
for v in vals:   # 両目の像は P の真上（水平位置 0）
    assert np.hypot(*z_pair(float(v[H]), float(v[n]), float(v[th]), 'sag')[1][:2]) < 1e-6
check(__file__, [('1', 'z_0', z0), ('2', 'z_1', z1), ('4', 'z_2', z2)], vals=vals, tol=1e-5,
      skip={('3', 'n'): '下で照合', ('3', 'H'): '下で照合', ('4', '値'): '下で照合'})
th3 = np.arcsin(0.80)
nn, HH = fsolve(lambda q: [z_pair(q[1], q[0], 1e-4, 'sag')[0] - 18.0, z_pair(q[1], q[0], th3, 'sag')[0] - 13.5], [1.5, 20], xtol=1e-13)
check(__file__, [('3', 'n', nn), ('3', 'H', HH), ('4', '値', z_pair(HH, nn, th3, 'tan')[0])], vals={}, tol=1e-5,
      skip={('1', 'z_0'): '上で照合', ('2', 'z_1'): '上で照合', ('4', 'z_2'): '上で照合'})
