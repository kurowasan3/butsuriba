# 海中の音波チャネル：近似を使わずに音線の方程式 dθ/ds = -(dc/dz) cosθ / c を数値積分（RK, イベント検出）し，
# 軸にもどる距離・時間・最大距離・形を求める．小さな θ0 で答えの近似式と比べる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
H, th0, c0, x, z, D = sp.symbols('H theta_0 c_0 x z D', positive=True)


def trace(Hv, t0, cv, xq=None):
    c = lambda zz: cv*(1 + zz**2/(2*Hv**2)); dc = lambda zz: cv*zz/Hv**2
    f = lambda s, y: [np.cos(y[2]), np.sin(y[2]), -dc(y[1])*np.cos(y[2])/c(y[1]), 1/c(y[1])]
    ev = lambda s, y: y[1]; ev.direction = -1; ev.terminal = True
    sol = solve_ivp(f, [1e-9*Hv, 10*Hv], [0, 0, t0, 0], events=ev, rtol=1e-12, atol=1e-15*Hv, dense_output=True)
    X, Z, TH, T = sol.y_events[0][0]
    from scipy.optimize import brentq as _b
    s_pi = _b(lambda s: sol.sol(s)[0] - np.pi*Hv, 1e-9*Hv, 10*Hv) if sol.sol(sol.t[-1])[0] > np.pi*Hv else None
    if s_pi is None:  # 軸にもどる点が πH より手前なら，そのまま積分を延長
        sol2 = solve_ivp(f, [1e-9*Hv, 10*Hv], [0, 0, t0, 0], rtol=1e-12, atol=1e-15*Hv, dense_output=True)
        s_pi = _b(lambda s: sol2.sol(s)[0] - np.pi*Hv, 1e-9*Hv, 10*Hv); T = sol2.sol(s_pi)[3]
    else:
        T = sol.sol(s_pi)[3]  # 水平距離 πH まで進む時間
    zmax = max(sol.sol(np.linspace(sol.t[0], sol.t[-1], 200001))[1])
    zx = None
    if xq is not None:
        from scipy.optimize import brentq
        s_at = brentq(lambda s: sol.sol(s)[0] - xq, 1e-9*Hv, sol.t_events[0][0])
        zx = sol.sol(s_at)[1]
    return X, T, zmax, zx


def theta2(sv):
    Hv, t0, zv = float(sv[H]), float(sv[th0]), float(sv[z])
    cz = 1 + zv**2/(2*Hv**2)
    return np.arccos(np.cos(t0)*cz)**2


T0 = 1e-4
vals = [{H: 2.0, th0: T0, c0: 1.5, x: 1.4, z: 0.6*2.0*T0, D: 0.3}, {H: 0.7, th0: 2*T0, c0: 0.9, x: 1.9, z: 0.3*0.7*2*T0, D: 0.05}]
g = lambda i: (lambda sv: trace(float(sv[H]), float(sv[th0]), float(sv[c0]), float(sv[x]))[i])
# T の θ0^2 の項が消えていること：θ0=0.02 でも相対差が θ0^2 よりずっと小さい（θ0^4 の程度）
Xb, Tb, _, _ = trace(1.0, 0.02, 1.0)
print('rel dT', Tb/np.pi - 1, ' rel dX', Xb/np.pi - 1)
assert abs(Tb/np.pi - 1) < 0.01*0.02**2
# 数値：H=10 km，D=1.0 km
Xn = trace(10.0, 1e-4, 1.5)[0]
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
# θ_max：z_max = D となる θ0 を二分法で
from scipy.optimize import brentq
thmax = lambda sv: brentq(lambda t: trace(float(sv[H]), t, 1.0)[2] - float(sv[D]), 1e-6, 0.5)
vals2 = [{H: 2.0, th0: T0, c0: 1.5, x: 1.4, z: 0.1, D: 2e-4}, {H: 0.7, th0: T0, c0: 0.9, x: 1.9, z: 0.1, D: 1e-4}]
check(__file__, [('1', 'θ^2', theta2), ('1', 'z_max', g(2)), ('2', 'z', g(3)), ('2', 'X', g(0)), ('4', 'T', g(1))], vals=vals, tol=1e-5,
      skip={('2', 'Xの値'): '下で照合', ('3', 'θ_max'): '下で照合', ('3', 'θ_maxの値'): '下で照合'})
check(__file__, [('3', 'θ_max', thmax)], vals=vals2, tol=1e-5,
      skip={('1', 'θ^2'): '上で照合', ('1', 'z_max'): '上で照合', ('2', 'z'): '上で照合', ('2', 'X'): '上で照合', ('4', 'T'): '上で照合',
            ('2', 'Xの値'): '下で照合', ('3', 'θ_maxの値'): '下で照合'})
thn = brentq(lambda t: trace(10.0, t, 1.0)[2] - 1.0, 1e-4, 0.5)
check(__file__, [('2', 'Xの値', Xn), ('3', 'θ_maxの値', thn)], vals={}, tol=1.5e-2,
      skip={('1', 'θ^2'): '上で照合', ('1', 'z_max'): '上で照合', ('2', 'z'): '上で照合', ('2', 'X'): '上で照合', ('4', 'T'): '上で照合', ('3', 'θ_max'): '上で照合'})
