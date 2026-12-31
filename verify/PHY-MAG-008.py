# PHY-MAG-008: 直交する一様な電場と磁場の中の荷電粒子．運動方程式を数値積分し，最大の x，時刻，平均の速度，輪の有無を調べる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
m, q, E, B, u = sp.symbols('m q E B u', real=True)
P = dict(m=2.0, q=1.5, E=0.9, B=1.2)
def run(u0, qq=P['q'], T=None):
    om = abs(qq)*P['B']/P['m']; T = T or 6*2*np.pi/om
    def rhs(t, y):
        x, yy, vx, vy = y
        return [vx, vy, qq/P['m']*(P['E'] + vy*P['B']), qq/P['m']*(-vx*P['B'])]
    return solve_ivp(rhs, [0, T], [0, 0, 0, u0], rtol=1e-11, atol=1e-13, dense_output=True, max_step=T/6000)
s = run(0.0)
xm = s.y[0].max(); k = np.argmax(s.y[0][: len(s.t)//6 + 50])
sp_ = np.hypot(s.y[2, k], s.y[3, k])
num = lambda e: float(e.subs({m: P['m'], q: P['q'], E: P['E'], B: P['B']}))
assert abs(xm/num(2*m*E/(q*B**2)) - 1) < 1e-6 and abs(sp_/num(2*E/B) - 1) < 1e-4
assert abs(s.t[k]/num(sp.pi*m/(q*B)) - 1) < 2e-3 and abs(s.y[1, k]/num(-sp.pi*m*E/(q*B**2)) - 1) < 2e-3
Tc = 2*np.pi*P['m']/(P['q']*P['B'])
vavg = (s.sol(6*Tc)[1] - s.sol(0)[1])/(6*Tc)
assert abs(vavg/num(-E/B) - 1) < 1e-6
# (3) x の最大値と直進
for u0 in (0.4, -0.3, 1.7):
    ss = run(u0)
    want = float((2*m*(E + u*B)/(q*B**2)).subs({m: P['m'], q: P['q'], E: P['E'], B: P['B'], u: u0}))
    assert abs(ss.y[0].max()/want - 1) < 1e-5
ss = run(-P['E']/P['B']); assert np.max(np.abs(ss.y[0])) < 1e-9
# (4) 輪をえがくか：y 方向の速度が正になる瞬間があるか（平均は負の向き）
def loops(u0):
    ss = run(u0); return np.max(ss.y[3][5:]) > 1e-6
vd = P['E']/P['B']
for u0, want in ((0.3, True), (-0.3, False), (-1.5*vd, False), (-2.4*vd, True), (-0.99*2*vd, False)):
    assert loops(u0) == want, (u0, want)
# (5) 電子（負の電荷）でも平均の速度は同じ
se = run(0.0, qq=-1.5)
assert abs((se.sol(6*Tc)[1] - se.sol(0)[1])/(6*Tc)/(-vd) - 1) < 1e-6 and se.y[0].min() < 0

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{m: 2.0, q: 1.5, E: .9, B: 1.2, u: .4}, {m: .37, q: 2.3, E: 1.7, B: .61, u: -1.1}]
check(__file__, [('1', 'x_max', 2*m*E/(q*B**2)), ('1', '速さ', 2*E/B), ('2', '時間', sp.pi*m/(q*B)), ('2', 'y', -sp.pi*m*E/(q*B**2)),
                 ('2', '平均の速さ', E/B), ('3', 'x_1', 2*m*(E + u*B)/(q*B**2)), ('3', '直進するu', -E/B)], vals=vals)
print('OK')
