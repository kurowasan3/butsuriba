# PHY-IND-049: 磁石つき台車とコイル．波形を数値で作って読み取り，抵抗をつないだ往復運動を数値積分する
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp, quad
P0, d, v, x, Vm, dt, M, R = sp.symbols('Phi_0 d v x V_m tau M R', positive=True)
Phi = P0*d**2/(x**2 + d**2)
p0, dd, vv = 0.05, 0.05, 1.7
# (1)(2)：時刻の関数として起電力を作り，数値で最大・最小・面積を読む
t = np.linspace(-1, 1, 400001); xs = vv*t
Phit = p0*dd**2/(xs**2 + dd**2); Vt = -np.gradient(Phit, t)
Vmax = Vt.max(); dT = t[np.argmax(Vt)] - t[np.argmin(Vt)]
area = np.trapezoid(np.where(Vt > 0, Vt, 0), t)
Vm_s = 3*sp.sqrt(3)*P0*v/(8*d); dt_s = 2*d/(sp.sqrt(3)*v)
assert abs(Vmax/float(Vm_s.subs({P0: p0, d: dd, v: vv})) - 1) < 1e-6
assert abs(dT/float(dt_s.subs({d: dd, v: vv})) - 1) < 1e-4
assert abs(area/(p0 - p0*dd**2/(vv**2 + dd**2)) - 1) < 1e-4 and abs(4*Vmax*dT/3/p0 - 1) < 1e-4
# (3)：力 F = V^2/(R v)，1回の通過での速さの減少（速さを変えて2通り，近似なし）
Mn, Rn = 0.25, 0.8
dPhi = sp.lambdify(x, sp.diff(Phi, x).subs({P0: p0, d: dd}))
def run(v0, T, W=40*dd):
    rhs = lambda t, y: [y[1], -dPhi(y[0])**2*y[1]/(Rn*Mn)]
    er = lambda t, y: y[0] - W; er.terminal = True; er.direction = 1
    el = lambda t, y: y[0] + W; el.terminal = True; el.direction = -1
    y = [-W*0.9999, v0]; t0 = 0; walls = 0
    while True:
        s = solve_ivp(rhs, [t0, T], y, events=[er, el], rtol=1e-11, atol=1e-14, max_step=dd/abs(v0)/5)
        if s.status != 1: break
        walls += 1; t0 = s.t[-1]; y = [s.y[0, -1], -s.y[1, -1]]
    return s.y[0, -1], s.y[1, -1], walls          # 右の壁・左の壁に当たった回数 = 通過しきった回数
dv_s = sp.pi*P0**2/(4*M*R*d)
dvn = float(dv_s.subs({P0: p0, M: Mn, R: Rn, d: dd}))
for v0 in (5*dvn, 9*dvn):
    W = 40*dd
    s = solve_ivp(lambda t, y: [y[1], -dPhi(y[0])**2*y[1]/(Rn*Mn)], [0, 2*W/v0*1.5], [-W, v0], rtol=1e-12, atol=1e-15, max_step=dd/v0/5)
    assert abs((v0 - s.y[1, -1])/dvn - 1) < 2e-3, (v0 - s.y[1, -1])/dvn   # ±40d の外の寄与はごくわずか
# 積分は数値でも π/16
assert abs(quad(lambda u: u**2/(1 + u**2)**4, -np.inf, np.inf)[0] - np.pi/16) < 1e-12
# (4)：v0 = 5/2 Δv で往復させる（壁は ±40d）
xend, vend, npass = run(2.5*dvn, 3000)
print('passes', npass, 'stop x', xend, 'v', vend)
assert npass == 2 and abs(xend) < 0.02*dd and abs(vend) < 1e-3*dvn

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{P0: p0, d: dd, v: vv, x: .03, M: Mn, R: Rn}, {P0: 1.3, d: .7, v: 2.3, x: -.4, M: 1.9, R: .37}]
for s_ in vals: s_[Vm] = float(Vm_s.subs(s_)); s_[dt] = float(dt_s.subs(s_))
check(__file__, [('1', 'V', -sp.diff(Phi, x)*v), ('1', 'V_m', Vm_s), ('1', 'τ', dt_s), ('2', 'Φ_0', P0), ('2', 'S', P0),
                 ('3', 'F', sp.diff(Phi, x)**2*v/R), ('3', 'Δv', dv_s), ('4', '通過しきる回数', 2), ('4', '止まる位置のx', 0)], vals=vals)
print('OK')
