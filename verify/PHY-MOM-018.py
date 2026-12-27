# J036-1: 2D elastic collision, mA = sqrt3 * mB, A deflected 30 deg
import sympy as sp
V,mB=sp.symbols('V m_B',positive=True)
mA=sp.sqrt(3)*mB
VA,VB,a,b=sp.symbols('V_A V_B alpha beta',positive=True)
al=sp.pi/6
# solve lab-frame conservation directly with unknowns VA,VB,beta
eqs=[sp.Eq(mA*V, mA*VA*sp.cos(al)+mB*VB*sp.cos(b)),
     sp.Eq(0, mA*VA*sp.sin(al)-mB*VB*sp.sin(b)),
     sp.Eq(mA*V**2, mA*VA**2+mB*VB**2)]
# numeric solve with V=1, mB=1 from multiple seeds
import itertools
sols=set()
for s0 in [(0.7,1.2,0.8),(0.4,1.2,0.25),(0.3,1.3,0.3),(0.9,1.0,0.7)]:
    try:
        r=sp.nsolve([e.lhs-e.rhs for e in [q.subs({V:1,mB:1}) for q in eqs]],[VA,VB,b],s0)
        sols.add(tuple(round(float(x),6) for x in r))
    except Exception as ex: print('fail',s0,ex)
for s in sols: print('VA,VB,beta(deg)=',s[0],s[1],s[2]*180/3.141592653589793)
print('expected case1 VA',float(sp.sqrt(3)-1),'VB',float((3*sp.sqrt(2)-sp.sqrt(6))/2),'beta 45')
print('expected case2 VA',float((sp.sqrt(3)-1)/2),'VB',float(sp.sqrt(6)/2),'beta 15')
# max deflection
chi=sp.symbols('chi')
tanA=sp.sin(chi)/(sp.sqrt(3)+sp.cos(chi))
cr=sp.solve(sp.diff(tanA,chi),chi); print('chi at max', cr, [sp.simplify(sp.atan(tanA.subs(chi,c))) for c in cr])
print('arcsin(1/sqrt3)=',float(sp.asin(1/sp.sqrt(3))*180/sp.pi))
# energy fraction to B
for VBv in [(3*sp.sqrt(2)-sp.sqrt(6))/2, sp.sqrt(6)/2]:
    print('fraction', sp.nsimplify(sp.simplify(VBv**2/(sp.sqrt(3)))), float(VBv**2/sp.sqrt(3)))
# impact parameter b=2r sin(beta)
print('b/r', float(2*sp.sin(sp.pi/4)), float(2*sp.sin(sp.pi/12)), sp.simplify(2*sp.sin(sp.pi/12)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
# 上の3本の保存の式の根を，丸めずに求め直す（β の小さい順）
_g=[sp.nsolve([q.subs({V:1,mB:1}).lhs-q.subs({V:1,mB:1}).rhs for q in eqs],[VA,VB,b],q0,prec=30) for q0 in sorted(sols,key=lambda q:q[2])]
assert len(_g)==2
_lo,_hi=_g; _r=sp.symbols('r',positive=True)
_vG=mA*V/(mA+mB)
_tm=max((tanA.subs(chi,c) for c in cr),key=lambda q:float(q))
_dg=lambda q: q*180/sp.pi
_bb=lambda q: 2*_r*sp.sin(q[2])                       # B は中心を結ぶ向き（A の進路と角 β）に動く．中心間の距離は 2r
_fr=lambda q: (mB*q[1]**2)/(mA*1)                     # V=1 としたときの運動エネルギーの比
check(__file__, [('1','v_G',_vG), ('2','tan(α_max)',_tm), ('3','β',[_dg(_lo[2]),_dg(_hi[2])]),
                 ('3','V_A（β が大きい方）',_hi[0]*V), ('3','V_B（β が大きい方）',_hi[1]*V), ('3','V_A（β が小さい方）',_lo[0]*V), ('3','V_B（β が小さい方）',_lo[1]*V),
                 ('4','b（β が大きい方）',_bb(_hi)), ('4','割合（β が大きい方）',_fr(_hi)), ('4','b（β が小さい方）',_bb(_lo)), ('4','割合（β が小さい方）',_fr(_lo))],
      vals=[{V:1.7,_r:.23,mB:1}, {V:.43,_r:1.9,mB:1}])
# (1) 円の半径：重心から見た A の速さ
assert abs(float((V-_vG)/V)-(3**.5-1)/2)<1e-12
for _q in _g: assert abs(float(sp.sqrt((_q[0]*sp.cos(al)-_vG/V)**2+(_q[0]*sp.sin(al))**2))-(3**.5-1)/2)<1e-9
