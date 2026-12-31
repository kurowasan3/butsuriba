# 穴のあいた板の電子レンズ：板と穴の電位を軸対称のラプラス方程式で数値的に解き（緩和法），電子の軌道を追って焦点距離を求める
import numpy as np
import sympy as sp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

# 格子 (z, r)：板 z=0，穴の半径 a=1．左の電場 E1，右の電場 E2（境界で一様電場の電位を与える）
def solve_field(E1, E2, L=8.0, Rm=8.0, h=0.1):
    from scipy.sparse import lil_matrix
    from scipy.sparse.linalg import spsolve
    nz, nr = int(round(2*L/h)) + 1, int(round(Rm/h)) + 1
    z = np.linspace(-L, L, nz); r = np.linspace(0, Rm, nr)
    i0 = nz//2
    idx = lambda i, j: i*nr + j
    A = lil_matrix((nz*nr, nz*nr)); b = np.zeros(nz*nr)
    for i in range(nz):
        for j in range(nr):
            k = idx(i, j)
            if i in (0, nz - 1) or j == nr - 1 or (i == i0 and r[j] >= 1.0):
                A[k, k] = 1; b[k] = -(E1 if z[i] < 0 else E2)*z[i] if i != i0 else 0.0
            elif j == 0:                                  # 軸上：∇²φ ≈ (φ_z+ + φ_z- - 2φ)/h² + 4(φ_r1 - φ)/h²
                A[k, k] = -6; A[k, idx(i+1, 0)] = 1; A[k, idx(i-1, 0)] = 1; A[k, idx(i, 1)] = 4
            else:
                c = h/(2*r[j])
                A[k, k] = -4; A[k, idx(i+1, j)] = 1; A[k, idx(i-1, j)] = 1; A[k, idx(i, j+1)] = 1 + c; A[k, idx(i, j-1)] = 1 - c
    phi = spsolve(A.tocsr(), b).reshape(nz, nr)
    return z, r, phi
E1, E2 = -0.5, 0.0
z, r, phi = solve_field(E1, E2)
h = z[1] - z[0]
Er = -(phi[:, 2] - phi[:, 0])/(2*h)      # r=h での動径成分 ≈ ∂φ/∂r
s = np.sum(Er)*h                          # ∫E_r dz（r=h）
print('∫E_r dz / r =', s/h, ' 予想 (E1-E2)/2 =', (E1 - E2)/2)
assert abs(s/h - (E1 - E2)/2) < 0.08*abs((E1 - E2)/2)
# 焦点距離：f = 4V/(E1-E2)，力積から 1/f = e r (E1-E2)/(2 m v^2) / r
V = 10.0
f_num = 2*V/(s/h)                         # m v^2 = 2eV → 1/f = (∫E_r dz / r)/(2V)
assert abs(f_num - 4*V/(E1 - E2))/abs(4*V/(E1 - E2)) < 0.08
EE1, EE2, rr, ee, vv, VV, dd, V0 = sp.symbols('E_1 E_2 r e v V d V_0')
f_gun = (4*V0/(-V0/dd)).simplify()
assert f_gun == -4*dd
vals = [{EE1: 1.3, EE2: -0.4, rr: 0.2, ee: 0.7, vv: 2.1, VV: 3.3, dd: 0.6}, {EE1: -0.5, EE2: 0.9, rr: 0.05, ee: 1.6, vv: 0.8, VV: 1.2, dd: 2.0}]
check(__file__, [('1', 'Φ', sp.pi*rr**2*(EE1 - EE2)), ('2', 'Δp_r', -ee*rr*(EE1 - EE2)/(2*vv)), ('3', 'f', 4*VV/(EE1 - EE2)), ('4', 'f', f_gun)], vals=vals)
