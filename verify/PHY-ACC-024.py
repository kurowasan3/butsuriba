# 移相回路：各枝の微分方程式 L di/dt + (R+r) i = V0 sin ωt を数値積分し，十分たった後の v_PQ の振幅と位相を直接測る
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def measure(V0, R, L, w, r=0.0):
    f = lambda t, y: [(V0*np.sin(w*t) - (R + r)*y[0])/L]
    tau = L/(R + r); t0 = 30*tau; T = 2*np.pi/w
    s = solve_ivp(f, (0, t0 + T), [0.0], rtol=1e-10, atol=1e-12, dense_output=True, method='DOP853')
    t = np.linspace(t0, t0 + T, 20000, endpoint=False); i = s.sol(t)[0]; di = (V0*np.sin(w*t) - (R + r)*i)/L
    VP = L*di + r*i            # 枝1：P の B に対する電位＝コイル(r 含む)の電圧
    VQ = R*i                   # 枝2：Q の B に対する電位＝下の抵抗の電圧
    v = VP - VQ
    amp = (v.max() - v.min())/2
    # 位相：v ≈ amp sin(wt + φ)
    c1 = 2*np.mean(v*np.sin(w*t)); c2 = 2*np.mean(v*np.cos(w*t)); phi = np.arctan2(c2, c1)
    return amp, phi % (2*np.pi), (i.max() - i.min())/2, (VP.max() - VP.min())/2

for w in [0.3, 1.0, 2.7]:
    amp, phi, I0, VP0 = measure(1.3, 0.9, 1.1, w)
    assert abs(amp - 1.3) < 1e-5
    assert abs(np.tan(phi/2) - 0.9/(w*1.1)) < 1e-4
    assert abs(I0 - 1.3/np.hypot(0.9, w*1.1)) < 1e-6
amp, phi, *_ = measure(1.0, 100, 0.020, 5.0e3); assert abs(phi - np.pi/2) < 1e-4
amp, phi, *_ = measure(1.0, 100, 0.020, np.sqrt(3)*5.0e3); assert abs(phi - np.pi/3) < 1e-4
amp_r, *_ = measure(1.0, 100, 0.020, 1.0, r=20); assert abs(amp_r - 2/3) < 1e-3
amp_rr, *_ = measure(1.0, 2.0, 0.5, 1.7, r=2.0); assert abs(amp_rr - 0.5*1.7/np.sqrt(16 + (0.5*1.7)**2)) < 1e-5
print('数値積分 OK')

V0, R, L, w, r = sp.symbols('V_0 R L ω r', positive=True)
Z = R + r + sp.I*w*L
vpq = V0*(r + sp.I*w*L - R)/Z
ampr = sp.sqrt(sp.simplify(sp.expand(vpq*sp.conjugate(vpq))))
vals = [{V0: 1.3, R: 0.9, L: 1.1, w: 0.7, r: 0.2}, {V0: 0.6, R: 2.2, L: 0.4, w: 3.1, r: 0.9}]
check(__file__, [('1', 'I_0', V0/sp.sqrt(R**2 + w**2*L**2)), ('1', 'V_P0', w*L*V0/sp.sqrt(R**2 + w**2*L**2)),
                 ('2', 'v_PQの振幅', V0), ('3', 'tan(φ/2)', R/(w*L)), ('3', 'ω_1', 100/0.020), ('3', 'ω_2', np.sqrt(3)*100/0.020),
                 ('4', 'v_PQの振幅', ampr), ('4', '比', sp.Rational(80, 120)),
                 ('5', 'v_PQの振幅', ampr.subs(r, R))], vals=vals, tol=5e-3)
