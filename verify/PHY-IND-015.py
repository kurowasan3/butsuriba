# T20012-1 verification: conducting ring falling along the axis of Bz = B0 + C z
import sympy as sp
import numpy as np

r, z, B0, C, a, m, g, R, v = sp.symbols('r z B0 C a m g R v', real=True)
Br = sp.Function('Br')
# div B = (1/r) d(r Br)/dr + dBz/dz = 0 with Br(0)=0
Bz = B0 + C*z
Br_sol = sp.integrate(-r*sp.diff(Bz, z), (r, 0, r))/r
print('B_r =', sp.simplify(Br_sol))
# flux & emf: ring moving down with speed v (z' = -v)
Phi = sp.pi*a**2*Bz
emf = sp.simplify(-sp.diff(Phi, z)*(-v))   # -dPhi/dt, positive = ccw from above
I = emf/R
print('emf (ccw positive) =', emf, '  I =', I)
# force on ring by direct integration of I dl x B, dl = a dphi phihat (ccw)
ph = sp.symbols('phi')
rhat = sp.Matrix([sp.cos(ph), sp.sin(ph), 0]); phat = sp.Matrix([-sp.sin(ph), sp.cos(ph), 0]); zhat = sp.Matrix([0, 0, 1])
Bvec = Br_sol.subs(r, a)*rhat + Bz*zhat
dF = I*a*phat.cross(Bvec)
F = sp.simplify(sp.Matrix([sp.integrate(dF[i], (ph, 0, 2*sp.pi)) for i in range(3)]))
print('net force =', F.T)
print('power check F_z v == I^2 R :', sp.simplify(F[2]*v - I**2*R) == 0)
vt = sp.solve(sp.Eq(F[2], m*g), v)
print('terminal speed =', vt)
# hoop: radial force per length = I*(phat x Bz zhat) . rhat = I Bz ; tension T = f * a
f_rad = sp.simplify((phat.cross(Bz*zhat)).dot(rhat))*I
T = sp.simplify((f_rad*a).subs(v, vt[0]))
print('hoop tension at terminal =', T, ' == mg(B0+Cz)/(pi a C)?', sp.simplify(T - m*g*(B0 + C*z)/(sp.pi*a*C)) == 0)
# half-ring force balance check numerically: force on half ring (phi in -pi/2..pi/2) x-component = 2T
half = sp.integrate((I*a*phat.cross(Bz*zhat))[0], (ph, -sp.pi/2, sp.pi/2))
print('half-ring radial resultant / 2 == T :', sp.simplify((half/2).subs(v, vt[0]) - T) == 0)
# numeric example
vals = {m: 2.0e-3, g: 9.8, R: 1.0e-3, a: 0.02, C: 5.0, B0: 0.4}
print('v_t numeric =', sp.N(vt[0].subs(vals)), 'm/s ; z where T=0 :', sp.N((-B0/C).subs(vals)))
print('T at z=0.10 m:', sp.N(T.subs(vals).subs(z, 0.10)), ' at z=-0.20:', sp.N(T.subs(vals).subs(z, -0.20)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_I=sp.Symbol('I')
_dF=_I*a*phat.cross(Bvec); _F=[sp.simplify(sp.integrate(q,(ph,0,2*sp.pi))) for q in _dF]       # 電流 I（上から見て反時計回り）の輪が受ける力
_vals=[{r:.13,z:.21,B0:.47,C:3.1,a:.029,m:.0023,g:9.8,R:.0014,v:.63,_I:5.2}, {r:.52,z:-.66,B0:1.3,C:.88,a:.17,m:.31,g:9.8,R:.27,v:1.9,_I:.74}]
check(__file__, [('1','B_r',Br_sol), ('2','I',I), ('3','合力の大きさ',_F[2]), ('3','v_f',vt[0]), ('4','T',T)], vals=_vals)
assert _F[0]==0 and _F[1]==0
for _n in _vals:
    assert I.subs(_n)>0 and _F[2].subs(_n)>0               # 反時計回り、鉛直上向き
    # (5) T<0 となるのは z<-B0/C
    _z0=float(sp.solve(T,z)[0].subs(_n)); _b=-_n[B0]/_n[C]; assert abs(_z0-_b)<=1e-9*abs(_b)
    _Tz=lambda zz: float(T.subs(z,zz).subs(_n)); assert _Tz(_b-.01)<0<_Tz(_b+.01)
assert not emf.has(z) and not vt[0].has(B0)                # 向きは変わらない、v_f は B0 によらない
