# PHY-DCC-022 検算：半球状に広がる電流の電位を数値で差分し，経路上の電位差・最大位置・推定値を別の道筋で求める
import sys, pathlib
import numpy as np, sympy as sp
from scipy.optimize import minimize_scalar
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def pot(p, I, rho, full=False):            # 点 p の電位（O を原点，海底は z=0）
    r = np.linalg.norm(p)
    return rho*I/((4 if full else 2)*np.pi*r)

# (1) 電場は電位の数値微分から
rho_, I_, r_ = 0.3, 1.7, 2.2
h = 1e-5
E_num = -(pot(np.array([r_ + h, 0, 0]), I_, rho_) - pot(np.array([r_ - h, 0, 0]), I_, rho_))/(2*h)
rho, I, r, d, s, x = sp.symbols('rho I r d s x', positive=True)
assert abs(E_num - float((rho*I/(2*sp.pi*r**2)).subs({rho: rho_, I: I_, r: r_}))) < 1e-6
# (2)(3) 経路 (x, b, hh) 上で，前後に d/2 ずらした点の電位差
def v_of(xx, b, hh, d_, I, rho, full=False):
    return pot(np.array([xx - d_/2, b, hh]), I, rho, full) - pot(np.array([xx + d_/2, b, hh]), I, rho, full)
b0, h0, dd = 3.0, 4.0, 1e-4
s0 = 5.0
for xx in (-2.0, 1.3, 6.0):
    assert abs(v_of(xx, b0, h0, dd, I_, rho_)/dd - rho_*I_*xx/(2*np.pi*(xx**2 + s0**2)**1.5)) < 1e-7
res = minimize_scalar(lambda xx: -v_of(xx, b0, h0, dd, I_, rho_), bounds=(0.1, 20), method='bounded', options={'xatol': 1e-10})
assert abs(res.x - s0/np.sqrt(2)) < 1e-4
vmax_num = -res.fun/dd
assert abs(vmax_num - rho_*I_/(3*np.sqrt(3)*np.pi*s0**2)) < 1e-8
# (4) 測定値から逆算：s = √2·5.0，h=b，I
sN = np.sqrt(2)*5.0; rhoN, dN, u = 0.20, 0.50, 0.45e-3
hN = bN = sN/np.sqrt(2)
EH = np.hypot(u, u)/dN
IN = 2*np.pi*sN**2*EH/rhoN
# 逆算した位置と電流で，H での上下・左右の電位差が 0.45 mV になることを確かめる（O は左 = +y 側）
pH = np.array([0, 0, 0]); O = np.array([0, bN, -hN])        # H を原点にした O の位置
P = lambda q: pot(q - O, IN, rhoN)
up = P(pH + [0, 0, -dN/2]) - P(pH + [0, 0, dN/2]); lr = P(pH + [0, dN/2, 0]) - P(pH + [0, -dN/2, 0])
assert abs(up - u) < 2e-6 and abs(lr - u) < 2e-6, (up, lr)
# (5) 全空間に広がる場合：同じ測定値を与える電流
I5 = 4*np.pi*sN**2*EH/rhoN
print('h,b,I,I5 =', hN, bN, IN, I5)
check(__file__, [('1', 'E', rho*I/(2*sp.pi*r**2)), ('1', 'V', rho*I/(2*sp.pi*r)),
                 ('2', 'v', rho*I*d*x/(2*sp.pi*(x**2 + s**2)**sp.Rational(3, 2))),
                 ('3', 'x_1', s/sp.sqrt(2)), ('3', 'v_max', rho*I*d/(3*sp.sqrt(3)*sp.pi*s**2)),
                 ('4', 'h', hN), ('4', 'b', bN), ('4', 'I', IN), ('5', '真の電流', I5)],
      vals=[{rho: 0.3, I: 1.7, r: 2.2, d: 0.4, s: 3.1, x: 1.2}, {rho: 1.1, I: 0.6, r: 0.7, d: 0.9, s: 1.4, x: -0.8}], tol=5e-3)
