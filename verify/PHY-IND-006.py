# N41-1: ring of two semicircular resistors around a solenoid-like flux region; path-dependent voltmeter
import sympy as sp, numpy as np
k,b,R1,R2,r,rv=sp.symbols('k b R1 R2 r r_V',positive=True)
eps=k*sp.pi*b**2
I=eps/(R1+R2)  # clockwise ring current
# meshes, clockwise currents J1 (upper half-disk), J2 (lower half-disk); diameter element resistance x
def mesh(x):
    J1,J2=sp.symbols('J1 J2')
    sol=sp.solve([sp.Eq(J1*R1+(J1-J2)*x,eps/2),sp.Eq(J2*R2+(J2-J1)*x,eps/2)],[J1,J2])
    return sol[J1],sol[J2]
J1,J2=mesh(r)
iAC=sp.simplify(J2-J1)  # current along diameter from A to C
print('i_AC (resistor r) =',sp.factor(iAC))
J1v,J2v=mesh(rv); Vb=sp.limit((J2v-J1v)*rv,rv,sp.oo)
print('voltmeter on diameter reading (A->C current * rV) =',sp.factor(Vb), ' expected',sp.factor(eps*(R1-R2)/(2*(R1+R2))))
# outside-routes: loops with no flux
print('upper route  V =',sp.simplify(I*R1),'  lower route V =',sp.simplify(-I*R2))
print('difference upper-lower =',sp.simplify(I*R1+I*R2-eps))
# r -> 0 check
print('r->0 J1,J2:',[sp.simplify(sp.limit(e,r,0)) for e in mesh(r)])
# Independent numeric check: discretized circuit via line integral of induced E (E_phi = -k b^2/(2 rho) outside b)
# EMF along a path = -∫E·dl ; diameter path: E_phi perpendicular? on the diameter through center E is tangential -> perpendicular to diameter, so ∫E·dl along diameter = 0.
# Upper arc from A(-a,0) clockwise to C(a,0): ∫E·dl where E clockwise-direction magnitude k b^2/(2a): path length pi a
a=2.0; kv=1.0; bv=1.0; R1v=3.0; R2v=1.0
Ecw=kv*bv**2/(2*a)   # induced E along clockwise direction (flux out of page increasing)
emf_upper=Ecw*np.pi*a; emf_lower=Ecw*np.pi*a
# with E-field picture: in arc, IR1 = emf_upper + (phi_A - phi_C) ; ring current I=(emf_u+emf_l)/(R1+R2)
Iv=(emf_upper+emf_lower)/(R1v+R2v)
phiA_minus_phiC=Iv*R1v-emf_upper   # electrostatic potential difference
# voltmeter on diameter: no induced E along diameter, so reads electrostatic difference
print('E-field method diameter reading',phiA_minus_phiC,' formula',float((eps*(R1-R2)/(2*(R1+R2))).subs({k:kv,b:bv,R1:R1v,R2:R2v})))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*(abs(float(b)) or 1)
_J1,_J2=[sp.limit(j,r,sp.oo) for j in mesh(r)]            # 直径の抵抗線が無いとき
assert sp.simplify(_J1-_J2)==0 and _J1.subs({k:1,b:1,R1:3,R2:1})>0      # 1つの電流で、時計回りが正
_vals=[{k:1.7,b:.43,R1:3.1,R2:1.2,r:.77}, {k:.36,b:1.9,R1:.94,R2:.58,r:4.3}]
check(__file__, [('1','I',_J1), ('3','電流の大きさ',iAC)], vals=_vals)
# (2) 答えの文中の式：外を通る配置は、電圧計と半円がつくる回路を貫く磁束が 0
for _n in _vals:
    _k,_b,_R1,_R2,_r=[_n[q] for q in (k,b,R1,R2,r)]
    assert _ok((_J1*R1).subs(_n),np.pi*_b**2*_k*_R1/(_R1+_R2)) and _ok(Vb.subs(_n),np.pi*_b**2*_k*(_R1-_R2)/(2*(_R1+_R2))) and _ok((-_J2*R2).subs(_n),-np.pi*_b**2*_k*_R2/(_R1+_R2))
    assert iAC.subs(_n)>0 and _ok(sp.limit(iAC*r,r,sp.oo).subs(_n),Vb.subs(_n))      # (3) A→C の向き、r→∞ で (イ) に一致
assert _ok(phiA_minus_phiC,Vb.subs({k:kv,b:bv,R1:R1v,R2:R2v}))       # 誘導電場の線積分による別計算
