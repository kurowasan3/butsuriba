# PHY-OSC-005 検算：水平な一様電場の中の鉛直面内の円運動
# 鉛直下向きから測った角 θ の運動方程式 mℓθ'' = -mg sinθ + qE cosθ を数値積分し，
# 張力を T = mℓθ'^2 + mg cosθ + qE sinθ（糸方向の運動方程式）から直接計算する．
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
m, g, l, v0, psi = sp.symbols('m g l v0 psi', positive=True)
def model(mv, gv, lv):
    qE = np.sqrt(3)*mv*gv
    acc = lambda th: (-mv*gv*np.sin(th) + qE*np.cos(th))/(mv*lv)
    ten = lambda th, w: mv*lv*w*w + mv*gv*np.cos(th) + qE*np.sin(th)
    return qE, acc, ten
mv, gv, lv = 0.7, 9.8, 1.3
qE, acc, ten = model(mv, gv, lv)
phi = brentq(acc, 0, np.pi/2)
T0 = ten(phi, 0.0)
# 小さな振動の周期
s = solve_ivp(lambda t, y: [y[1], acc(y[0])], [0, 10], [phi + 1e-4, 0], rtol=1e-12, atol=1e-14, dense_output=True, max_step=1e-3)
ts = np.linspace(0, 10, 200001); th = s.sol(ts)[0] - phi
zc = ts[1:][(th[:-1] > 0) & (th[1:] <= 0)]
tau = zc[1] - zc[0]
print('phi', phi, ' T0', T0, ' tau', tau)
def loop(v0v, rod=False):
    w0 = v0v/lv
    def rhs(t, y): return [y[1], acc(y[0])]
    ev = lambda t, y: y[0] - (phi + 2*np.pi); ev.terminal = True
    stop = lambda t, y: y[1]; stop.terminal = True
    sl = lambda t, y: ten(y[0], y[1]); sl.terminal = True
    evs = [ev, stop] + ([] if rod else [sl])
    so = solve_ivp(rhs, [0, 200], [phi, w0], events=evs, rtol=1e-12, atol=1e-14, max_step=1e-3, dense_output=True)
    T = ten(so.y[0], so.y[1])
    i = int(np.argmin(T))
    from scipy.optimize import minimize_scalar
    if 0 < i < len(so.t)-1:
        r = minimize_scalar(lambda t: ten(*so.sol(t)), bracket=(so.t[i-1], so.t[i], so.t[i+1]))
        loop.tmin = so.sol(r.x)[0]; loop.Tmin = r.fun
    return len(so.t_events[0]) > 0, so.y[0] - phi, T
ok, ps, T = loop(np.sqrt(12*gv*lv))
print('loop', ok, ' Tmax/Tmin', T.max()/T.min())
thmin = loop.tmin; Tmin_main = loop.Tmin
# 張力最小の位置：O からの高さ -ℓcosθ，水平位置 ℓ sinθ
print('min at height', -lv*np.cos(thmin), ' x', lv*np.sin(thmin))
assert abs(-lv*np.cos(thmin) - lv/2) < 1e-6 and lv*np.sin(thmin) < 0
# T(ψ) の式との比較
Tf = sp.lambdify((m, g, l, v0, psi), m*v0**2/l + 2*m*g*(3*sp.cos(psi) - 2))
assert np.max(np.abs(T - Tf(mv, gv, lv, np.sqrt(12*gv*lv), ps))) < 1e-6
# 糸：境界 sqrt(10gℓ)，棒：sqrt(8gℓ)
b1 = np.sqrt(10*gv*lv); b2 = np.sqrt(8*gv*lv)
assert loop(b1*1.001)[0] and not loop(b1*0.999)[0]
assert loop(b2*1.001, True)[0] and not loop(b2*0.999, True)[0]

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_v = [{m: mv, g: gv, l: lv, v0: 6.0, psi: 1.1}]
evp = lambda t, y: y[0] - (phi + 1.1); evp.terminal = True
sp_ = solve_ivp(lambda t, y: [y[1], acc(y[0])], [0, 10], [phi, 6.0/lv], events=evp, rtol=1e-12, atol=1e-14)
T_at = ten(*sp_.y_events[0][0])
check(__file__, [('1', 'φ', phi), ('1', 'T_0', T0), ('2', 'τ', tau), ('4', '比', T.max()/Tmin_main), ('4', '高さ', -lv*np.cos(thmin)),
                 ('3', 'T', T_at)], vals=_v, tol=1e-4)
check(__file__, [('1', 'φ', sp.atan(sp.sqrt(3))), ('1', 'T_0', sp.sqrt((m*g)**2 + 3*(m*g)**2)), ('2', 'τ', 2*sp.pi*sp.sqrt(l/(2*g))),
                 ('3', 'T', m*v0**2/l + 2*m*g*(3*sp.cos(psi) - 2)), ('4', '比', 7), ('4', '高さ', l/2)],
      vals=[{m: 0.7, g: 9.8, l: 1.3, v0: 5.0, psi: 1.1}, {m: 2.1, g: 9.8, l: 0.4, v0: 3.3, psi: 2.9}])
