# PHY-IND-042: 導線でつないだ2枚のファラデー円板．円板を細い輪に分けて起電力・力のモーメントを積分し，回転の運動方程式を数値積分する
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar
B1, B2, a, b, w1, R, J, Nf, w2, wf = sp.symbols('B_1 B_2 a b omega_1 R J N_f omega_2 omega_f', positive=True)
rr, I = sp.symbols('rr I', positive=True)
emf1 = sp.integrate(B1*w1*rr, (rr, 0, a))           # 半径方向に v×B を積分
emf2 = sp.integrate(B2*w2*rr, (rr, 0, b))
torque2 = sp.integrate(I*B2*rr, (rr, 0, b))           # 半径 rr の部分の力 I B dr に腕 rr
Icur = (emf1 - emf2)/R
I0 = Icur.subs(w2, 0); N0 = torque2.subs(I, I0)
wF = sp.solve(sp.Eq(Icur, 0), w2)[0]
Tc = 1/sp.diff(-torque2.subs(I, Icur)/J, w2)
# (4)
w2p = sp.solve(sp.Eq(torque2.subs(I, Icur), Nf), w2)[0]
Ip = Icur.subs(w2, w2p)
P = Nf*w2p
# 数値（(2)(3)）：エネルギーを数値積分
p = {B1: .8, B2: .5, a: .3, b: .2, w1: 50.0, R: .02, J: 3e-3, Nf: 0.0}
f2 = sp.lambdify((w2,), (torque2.subs(I, Icur)/J).subs(p)); fI = sp.lambdify((w2,), Icur.subs(p))
def rhs(t, y):
    om, Wm, Hj = y
    i = fI(om)
    return [f2(om), float(emf1.subs(p))*i, i*i*p[R]]
s = solve_ivp(rhs, [0, 60], [0, 0, 0], rtol=1e-11, atol=1e-13, dense_output=True)
wfn = s.y[0, -1]
assert abs(wfn/float(wF.subs(p)) - 1) < 1e-8
assert abs(s.y[1, -1]/(p[J]*wfn**2) - 1) < 1e-6 and abs(s.y[2, -1]/(0.5*p[J]*wfn**2) - 1) < 1e-6
t1 = 0.3; Tn = -t1/np.log(1 - s.sol(t1)[0]/wfn)
assert abs(Tn/float(Tc.subs(p)) - 1) < 1e-6
# (4)(5)：摩擦ありで b を数値的に最適化
q = {B1: .8, B2: .5, a: .3, w1: 50.0, R: .02, Nf: .05}
Pb = sp.lambdify(b, P.subs(q))
res = minimize_scalar(lambda x: -Pb(x), bounds=(0.01, 2), method='bounded', options={'xatol': 1e-12})
bopt = sp.sqrt(8*R*Nf/(B1*B2*a**2*w1)); Pmax = B1**2*a**4*w1**2/(16*R)
assert abs(res.x/float(bopt.subs(q)) - 1) < 1e-5 and abs(-res.fun/float(Pmax.subs(q)) - 1) < 1e-9
eta = sp.simplify((P/(emf1*Ip)).subs(b, bopt))
assert sp.simplify(eta - sp.Rational(1, 2)) == 0
# 摩擦ありの運動方程式を数値積分して定常角速度を確かめる
pp = dict(q); pp[b] = .2; pp[J] = 3e-3
g4 = sp.lambdify((w2,), ((torque2.subs(I, Icur) - Nf)/J).subs(pp))
s4 = solve_ivp(lambda t, y: [g4(y[0])], [0, 80], [1e-9], rtol=1e-11, atol=1e-13)
assert abs(s4.y[0, -1]/float(w2p.subs(pp)) - 1) < 1e-7

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{B1: .8, B2: .5, a: .3, b: .2, w1: 50.0, R: .02, J: 3e-3, Nf: .05, w2: 11.0}, {B1: 1.7, B2: .37, a: 1.1, b: .63, w1: 2.3, R: 1.9, J: .41, Nf: .13, w2: .7}]
for v in vals: v[wf] = float(wF.subs(v))
check(__file__, [('1', 'I_0', I0), ('1', 'N_0', N0), ('2', '電流', Icur), ('2', 'ω_f', wF), ('2', 'T', Tc),
                 ('3', 'W', J*wf**2), ('3', 'H', J*wf**2/2), ('4', "ω_2'", w2p), ('4', "I'", Ip),
                 ('5', 'b', bopt), ('5', 'P_max', Pmax), ('5', 'η', eta)], vals=vals)
print('OK')
