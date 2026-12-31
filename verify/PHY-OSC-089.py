# PHY-OSC-089 : 円すい面の内側の運動（3次元の直交座標で，面に拘束した運動を数値積分して確かめる）
import numpy as np, sympy as sp, sys, pathlib
from scipy.integrate import solve_ivp
g, s0, b = sp.symbols('g s_0 beta', positive=True)
def sim(gv, s0v, bt, eps, tmax):
    # 面：z = r tanβ（r=√(x²+y²)）。拘束 h(X) = z - tanβ r = 0。垂直抗力 λ∇h
    tb = np.tan(bt)
    def f(t, S):
        X, V = S[:3], S[3:]
        x, y, z = X; r = np.hypot(x, y)
        grad = np.array([-tb*x/r, -tb*y/r, 1.0])
        # ヘッセ行列（r 部分）
        Hm = -tb*(np.eye(2)/r - np.outer([x, y], [x, y])/r**3)
        vv = V[:2] @ Hm @ V[:2]
        gvec = np.array([0, 0, -gv])
        lam = -(vv + grad @ gvec)/(grad @ grad)
        A = gvec + lam*grad
        return np.concatenate([V, A])
    r0 = s0v*np.cos(bt); vc = np.sqrt(gv*s0v*np.sin(bt))
    S0 = [r0, 0, r0*tb, eps*vc*np.cos(bt), vc, eps*vc*np.sin(bt)]   # 母線方向に少しの速度
    return solve_ivp(f, [0, tmax], S0, rtol=1e-11, atol=1e-12, dense_output=True, max_step=0.01)
gv, s0v = 9.8, 0.8
for bt in [np.radians(30), np.radians(50)]:
    Om = np.sqrt(gv*np.sin(bt)/s0v)/np.cos(bt); ws = np.sqrt(3*gv*np.sin(bt)/s0v)
    sol = sim(gv, s0v, bt, 1e-3, 40)
    ts = np.linspace(0, 40, 400001); X = sol.sol(ts)
    s = np.hypot(np.hypot(X[0], X[1]), X[2])
    # 最大の位置の時刻
    idx = [i for i in range(1, len(s)-1) if s[i] > s[i-1] and s[i] >= s[i+1]]
    Ts = np.mean(np.diff(ts[idx]))
    assert abs(2*np.pi/Ts - ws)/ws < 1e-3, (2*np.pi/Ts, ws)
    phi = np.unwrap(np.arctan2(X[1], X[0]))
    dphi = np.degrees(np.mean(np.diff(phi[idx])))
    print('beta', np.degrees(bt), 'ws/Om', ws/Om, 'apsidal angle', dphi)
    if abs(bt - np.radians(30)) < 1e-9:
        assert abs(dphi - 240) < 0.3
# 溝の中：s'' = Ω² cos²β s − g sinβ の線形化で不安定
bt = np.radians(30); Om = np.sqrt(gv*np.sin(bt)/s0v)/np.cos(bt)
r = solve_ivp(lambda t, y: [y[1], Om**2*np.cos(bt)**2*y[0] - gv*np.sin(bt)], [0, 5], [s0v*1.001, 0], rtol=1e-10)
assert r.y[0][-1] > s0v*1.5
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{g: 9.8, s0: 0.8, b: 0.5}, {g: 9.8, s0: 1.7, b: 1.1}]
vc = sp.sqrt(g*s0*sp.sin(b)); Om = vc/(s0*sp.cos(b)); ws = sp.sqrt(3*g*sp.sin(b)/s0)
check(__file__, [('1', 'v_c', vc), ('1', 'Ω', Om), ('2', 'ω_s', ws), ('3', 'ω_s/Ω', sp.simplify(ws/Om)),
                 ('4', '角', 240), ('4', '周回数', 2)], vals=vals)
