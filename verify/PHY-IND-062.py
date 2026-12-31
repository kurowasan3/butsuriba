# PHY-IND-062: 三角形の回路．磁束は面積分，力は辺ごとの J dl×B を数値で足し，力積は任意の電流の変え方で数値積分
import numpy as np, sympy as sp
from scipy.integrate import dblquad, quad
mu0, I, I0, b, d, R, T, J = sp.symbols('mu_0 I I_0 b d R T J', positive=True)
pm, pb, pd, pR = 1.0, 0.6, 0.4, 2.0
Bz = lambda x, cur: pm*cur/(2*np.pi*x)
# 磁束（I=1）
Phin = dblquad(lambda y, x: Bz(x, 1.0), pd, 2*pd, lambda x: -pb*(2*pd - x)/(2*pd), lambda x: pb*(2*pd - x)/(2*pd))[0]
k = float((mu0*b*(2*sp.log(2) - 1)/(2*sp.pi)).subs({mu0: pm, b: pb}))
assert abs(Phin - k) < 1e-10
# 力：周回して x 成分 J * B * dy を足す（電流の向き P→S→Q→P は底辺 Q→P で上向き）
pts = [(pd, pb/2), (2*pd, 0), (pd, -pb/2), (pd, pb/2)]
def Fx(Jv, cur, N=20000):
    s = 0
    for (x1, y1), (x2, y2) in zip(pts[:-1], pts[1:]):
        tt = (np.arange(N) + .5)/N; x = x1 + (x2 - x1)*tt; dy = (y2 - y1)/N
        s += np.sum(Jv*Bz(x, cur)*dy)
    return s   # dl×(B ez) の x 成分 = B dy．負なら ℓ に近づく向き
G = float((mu0*b*(1 - sp.log(2))/(2*sp.pi*d)).subs({mu0: pm, b: pb, d: pd}))
# 底辺は Q→P で上向き（ℓ と同じ向き）のとき引力になることを確認：電流の向きを Q→P にとると周回は P→S→Q の逆
f = -Fx(1.0, 1.0)
assert abs(abs(f) - G) < 1e-6
# 力積：いろいろな電流の変え方
def impulse(Ifun, dIfun, T0):
    return quad(lambda t: G*(-k*dIfun(t)/pR)*Ifun(t), 0, T0, limit=200)[0]
pI0 = 3.0
P_lin = impulse(lambda t: pI0*(1 - t/2), lambda t: -pI0/2, 2)
P_cos = impulse(lambda t: pI0*np.cos(np.pi*t/2)**2*(1 + 0.8*np.sin(3*t)), lambda t: pI0*(-np.pi*np.cos(np.pi*t/2)*np.sin(np.pi*t/2)*(1 + 0.8*np.sin(3*t)) + np.cos(np.pi*t/2)**2*2.4*np.cos(3*t)), 1)
P_rev = impulse(lambda t: pI0*np.cos(np.pi*t), lambda t: -pI0*np.pi*np.sin(np.pi*t), 1)
Pf = mu0**2*I0**2*b**2*(2*sp.log(2) - 1)*(1 - sp.log(2))/(8*sp.pi**2*R*d)
pv = float(Pf.subs({mu0: pm, I0: pI0, b: pb, R: pR, d: pd}))
assert abs(P_lin - pv) < 1e-9 and abs(P_cos - pv) < 1e-7 and abs(P_rev) < 1e-9

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{mu0: 1.3, I: .7, I0: 2.1, b: .6, d: .4, R: 2, T: 1.7, J: .9}, {mu0: .4, I: 1.7, I0: .3, b: 1.6, d: 1.1, R: .5, T: .3, J: 2.9}]
check(__file__, [('1', 'Φ', mu0*I*b*(2*sp.log(2) - 1)/(2*sp.pi)), ('2', 'J', mu0*I0*b*(2*sp.log(2) - 1)/(2*sp.pi*R*T)),
                 ('3', 'F', mu0*J*I*b*(1 - sp.log(2))/(2*sp.pi*d)), ('4', 'P', Pf), ('5', "P'", 0)], vals=vals)
print('OK')
