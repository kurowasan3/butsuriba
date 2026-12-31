# PHY-IND-037: 傾いた磁場の中を水平に引かれる導体棒．ベクトルの外積で起電力と力を計算し，運動方程式を数値積分する
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
m, g, F, B, l, R, th, v = sp.symbols('m g F B l R theta v', positive=True)
xh, yh, zh = sp.Matrix([1, 0, 0]), sp.Matrix([0, 1, 0]), sp.Matrix([0, 0, 1])   # x：レール右向き，z：鉛直上向き，y：棒の向き
Bv = B*(sp.sin(th)*xh + sp.cos(th)*zh)
emf_vec = (v*xh).cross(Bv)                 # 単位電荷が受ける力
emf = sp.simplify(emf_vec.dot(yh)*l)       # 棒に沿った起電力（+y 向き）
I = emf/R                                  # +y 向きの電流（符号つき）
Fm = sp.simplify((I*l*yh).cross(Bv))
Ih, Fx, Fz = sp.simplify(sp.Abs(I)), sp.simplify(-Fm[0]), sp.simplify(Fm[2])
print('emf', emf, 'Fx', Fm[0], 'Fz', Fm[2])
assert Fm[0].subs({B: 1, l: 1, R: 1, v: 1, th: .3}) < 0 and Fm[2].subs({B: 1, l: 1, R: 1, v: 1, th: .3}) > 0   # 左向き・上向き
vf = sp.solve(sp.Eq(F + Fm[0], 0), v)[0]
tau = m/sp.diff(-Fm[0], v)
Nf = sp.simplify(m*g - Fm[2].subs(v, vf))
# 数値：運動方程式を積分して終端速度・時定数・垂直抗力
p = dict(m=.2, g=9.8, F=1.1, B=.9, l=.5, R=.3, th=.6)
sub = {m: p['m'], g: p['g'], F: p['F'], B: p['B'], l: p['l'], R: p['R'], th: p['th']}
fx = sp.lambdify(v, (F + Fm[0]).subs(sub)/p['m'])
s = solve_ivp(lambda t, y: [fx(y[0])], [0, 30], [0], dense_output=True, rtol=1e-11, atol=1e-13)
vfn = s.y[0, -1]; t1 = 0.05
tau_n = -t1/np.log(1 - s.sol(t1)[0]/vfn)
assert abs(vfn/float(vf.subs(sub)) - 1) < 1e-8 and abs(tau_n/float(tau.subs(sub)) - 1) < 1e-6
# (4)：浮き上がらない範囲で θ を変えたときの終端速度の上限（数値で θ の上限を探す）
Nfun = sp.lambdify(th, Nf.subs({m: p['m'], g: p['g'], F: p['F']}))
thc = brentq(Nfun, 1e-6, np.pi/2 - 1e-6)
vmax_num = float(vf.subs({F: p['F'], B: p['B'], l: p['l'], R: p['R'], th: thc}))
vmax = R*(F**2 + m**2*g**2)/(F*B**2*l**2)
assert abs(vmax_num/float(vmax.subs(sub)) - 1) < 1e-9
# (5) 左向きに動くと鉛直成分は下向き
assert Fm[2].subs({B: 1, l: 1, R: 1, th: .3}).subs(v, -1) < 0

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{m: .2, g: 9.8, F: 1.1, B: .9, l: .5, R: .3, th: .6, v: 2.3}, {m: 1.7, g: 9.8, F: 4.1, B: 1.3, l: .27, R: 2.1, th: 1.1, v: .37}]
check(__file__, [('1', 'I', Ih), ('1', '水平成分', Fx), ('1', '鉛直成分', Fz), ('2', 'v_f', vf), ('2', 'τ', tau),
                 ('3', 'N_f', Nf), ('4', 'v_max', vmax)], vals=vals)
print('OK')
