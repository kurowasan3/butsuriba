# 点電荷が引き上げる導体液面：鏡像の2つの点電荷の電場をベクトルで足して面密度を出し，盛り上がりを面積分して体積を確かめる
import numpy as np, sympy as sp
from scipy.integrate import quad
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

eps, q, H, rho, g = 0.8, 1.3, 0.9, 2.0, 1.7
k = 1/(4*np.pi*eps)
def Efield(x, z):                       # 液面 z=0，電荷 (0,H)，鏡像 (0,-H)
    E = np.zeros(2)
    for qq, zz in [(q, H), (-q, -H)]:
        d = np.array([x, z - zz]); E += k*qq*d/np.linalg.norm(d)**3
    return E
r = 0.7
Ev = Efield(r, 1e-9)
assert abs(Ev[0]) < 1e-9                # 液面に垂直
sigma = eps*Ev[1]                       # 上向きを正とした法線成分 × ε0（下向きの電場 → 負）
h = lambda r: (eps*Efield(r, 1e-12)[1])**2/(2*eps*rho*g)
h0 = h(0.0)
r_half = brentq(lambda r: h(r) - h0/2, 1e-6, 5*H)
V = quad(lambda r: h(r)*2*np.pi*r, 0, np.inf, limit=200)[0]
assert abs(V - q**2/(16*np.pi*eps*rho*g*H**2))/V < 1e-6
assert abs(r_half/H - np.sqrt(2**(1/3) - 1)) < 1e-6
qs, Hs, rs, e0, rhos, gs = sp.symbols('q H r ε_0 ρ g', positive=True)
Esym = qs*Hs/(2*sp.pi*e0*(rs**2 + Hs**2)**sp.Rational(3, 2))
v1 = {qs: q, Hs: H, rs: r, e0: eps, rhos: rho, gs: g}
assert abs(float(Esym.subs(v1)) + Ev[1]) < 1e-9 and abs(float((-e0*Esym).subs(v1)) - sigma) < 1e-9
assert abs(float((qs**2/(8*sp.pi**2*e0*rhos*gs*Hs**4)).subs(v1)) - h0) < 1e-9
vals = [v1, {qs: 0.4, Hs: 2.1, rs: 1.3, e0: 1.6, rhos: 0.7, gs: 3.0}]
check(__file__, [('1', 'E', Esym), ('1', 'σ', -e0*Esym), ('2', 'h_0', qs**2/(8*sp.pi**2*e0*rhos*gs*Hs**4)),
                 ('3', 'r_1/2', Hs*r_half/H), ('3', '倍', r_half/H), ('4', 'V', qs**2/(16*sp.pi*e0*rhos*gs*Hs**2)),
                 ('5', 'h_0の倍', 2**4), ('5', 'Vの倍', 2**2)], vals=vals, tol=1e-2)
