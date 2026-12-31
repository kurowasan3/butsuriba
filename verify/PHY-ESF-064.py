# 線電荷のまわりの双極子：2球の力を正確に（d 有限・小）計算して重心の運動を数値積分
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
k, lam, q, d, m, r, r0, v0, Tc = sp.symbols('k lambda q d m r r_0 v_0 T_c', positive=True)
F = 2*k*lam*q*(1/(r - d/2) - 1/(r + d/2))
Fl = sp.limit(F*r**2/d, d, 0)*d/r**2
V = -2*k*lam*sp.log(r)
U = sp.series(q*(V.subs(r, r + d/2) - V.subs(r, r - d/2)), d, 0, 2).removeO()
vc = sp.sqrt(sp.solve(sp.Eq(2*m*sp.Symbol('w')**2/r0, Fl.subs(r, r0)), sp.Symbol('w'))[0]**2) if False else sp.sqrt(Fl.subs(r, r0)*r0/(2*m))
Tcv = 2*sp.pi*r0/vc
# 数値：k λ q = 1, m = 1, r0 = 1, d = 1e-3（力は正確な式）
kv, dv, mv, r0v = 1.0, 1e-3, 1.0, 1.0
def Fex(rr): return 2*kv*(1/(rr - dv/2) - 1/(rr + dv/2))   # kλq=1
vcn = float(vc.subs({k: 1, lam: 1, q: 1, d: dv, m: mv, r0: r0v}))
Tcn = 2*np.pi*r0v/vcn
v0n = 2/np.sqrt(3)*vcn
def rhs(t, y):
    x, yy, vx, vy = y; rr = np.hypot(x, yy); a = -Fex(rr)/(2*mv)/rr
    return [vx, vy, a*x, a*yy]
ev = lambda t, y: y[0]*y[2] + y[1]*y[3]; ev.direction = -1   # dr/dt が + から - へ（最大）
s = solve_ivp(rhs, [0, 3*Tcn], [r0v, 0, 0, v0n], events=ev, rtol=1e-11, atol=1e-13)
tm = s.t_events[0][0]; ym = s.y_events[0][0]
rmax = np.hypot(ym[0], ym[1]); vmax = np.hypot(ym[2], ym[3]); ang = np.degrees(np.arctan2(ym[1], ym[0])) % 360
print(rmax, vmax/v0n, ang, tm/Tcn)
assert abs(ang - 180) < 0.05
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
Vs = [{k: 1.3, lam: 0.7, q: 0.9, d: 0.4, m: 1.7, r: 2.2, r0: 1.1, v0: 0.8, Tc: 1.9}, {k: 0.6, lam: 1.4, q: 2.1, d: 0.2, m: 0.5, r: 0.9, r0: 3.0, v0: 1.6, Tc: 0.7}]
check(__file__, [('1', 'F', Fl), ('1', 'U', U), ('2', 'v_c', vc), ('2', 'T_c', Tcv), ('3', 'r_max', rmax*r0),
                 ('3', '速さ', vmax/v0n*v0), ('4', '回転角', ang), ('4', '時間', tm/Tcn*Tc)], vals=Vs, tol=1e-4)
