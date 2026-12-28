# N62-1 recoil shift, resonance absorption, moving source cone
import sympy as sp, numpy as np
M,c,dE,E,u,th=sp.symbols('M c DeltaE E u theta',positive=True)
# (1) emission at rest: E + E^2/(2Mc^2) = dE
Ee=sp.solve(sp.Eq(E+E**2/(2*M*c**2),dE),E); Ee=[s for s in Ee if s.subs({M:1,c:1,dE:sp.Rational(1,10)})>0][0]
eps=sp.Symbol('epsilon',positive=True)
print('(1) Ee series:',sp.series(Ee.subs(dE,eps*M*c**2)/(M*c**2),eps,0,3))
# (2) absorption at rest: dE + E^2/(2Mc^2) = E
Ea=sp.solve(sp.Eq(dE+E**2/(2*M*c**2),E),E); Ea=min(Ea,key=lambda s: s.subs({M:1,c:1,dE:sp.Rational(1,10)}))
print('(2) Ea series:',sp.series(Ea.subs(dE,eps*M*c**2)/(M*c**2),eps,0,3))
print('    Ea-Ee series:',sp.series((Ea-Ee).subs(dE,eps*M*c**2)/(M*c**2),eps,0,3))
# (3) moving source: momentum/energy -> dE = E(1 - u cos/c + E/(2Mc^2))
ux,uy=sp.symbols('ux uy')
up2=(u-E*sp.cos(th)/(M*c))**2+(E*sp.sin(th)/(M*c))**2
rel=sp.simplify(M*u**2/2+dE-(M*up2/2+E))
print('(3) energy balance -> dE =',sp.solve(rel,dE)[0].expand())
cos_res=sp.solve(sp.Eq(sp.solve(rel,dE)[0], sp.solve(sp.Eq(dE+E**2/(2*M*c**2),E),dE)[0]),sp.cos(th))
print('    cos(theta) for resonance:',cos_res)
# ---- new (5): after-process velocities are perpendicular, KE conserved (equal-mass elastic collision) ----
Ea_s,cth=sp.symbols('E_a costh',positive=True)
umin_s=Ea_s/(M*c)
cos_cond=Ea_s/(M*u*c)
n=sp.Matrix([cos_cond, sp.sqrt(1-cos_cond**2)])
U=sp.Matrix([u,0])
vB=umin_s*n
vA=U-umin_s*n
print('vA.vB =',sp.simplify(vA.dot(vB)))
print('|vA|^2 - (u^2-umin^2) =',sp.simplify(vA.dot(vA)-(u**2-umin_s**2)))
print('KE balance =',sp.simplify(M*u**2/2 - M*vA.dot(vA)/2 - M*vB.dot(vB)/2))
# full energy check incl. internal energy: dE(Ea) from absorption relation
dE_of_Ea=Ea_s-Ea_s**2/(2*M*c**2)
print('emission energy balance (A):',sp.simplify(M*u**2/2+dE_of_Ea-(M*vA.dot(vA)/2+Ea_s)))
print('absorption energy balance (B):',sp.simplify(Ea_s-(dE_of_Ea+M*vB.dot(vB)/2)))
print('u=umin -> vA =',sp.simplify(vA.subs(u,umin_s)).T)
# numeric spot check with arbitrary values
vals={M:57*1.66e-27,c:3e8,Ea_s:14.4e3*1.6e-19,u:100.0}
print('numeric vA.vB',float(vA.dot(vB).subs(vals)),' |vA|',float(sp.sqrt(vA.dot(vA)).subs(vals)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_D,_um=sp.symbols('Δ u_min',positive=True)                 # 採点器は ΔE を Δ×E と読む
_first=lambda X: sp.series(X.subs(dE,eps*M*c**2),eps,0,3).removeO().subs(eps,dE/(M*c**2))    # 厳密解の1次補正まで
_dE3=sp.solve(rel,dE)[0]                                   # (3) 運動量・エネルギー保存から
_cos=cos_res[0].subs(E,Ea_s)                               # (4) E=E_a で静止原子に吸収される条件
_u0=sp.solve(sp.Eq(_cos,1),u)[0]                           # cosθ=1 となる u
_nn=sp.Matrix([_cos,sp.sqrt(1-_cos**2)]); _pg=Ea_s/c*_nn    # 光子の運動量
_wB=_pg/M; _wA=sp.Matrix([u,0])-_pg/M                      # 運動量保存
_tou=lambda X: sp.simplify(X).subs(Ea_s,sp.solve(sp.Eq(_u0,_um),Ea_s)[0])
_ab=lambda w: _tou(sp.sqrt(sp.simplify(w.dot(w))))
_V=[{_D:.013,E:1.7,M:2.3,c:3.1,u:1.9,th:.7,Ea_s:2.9,_um:.83}, {_D:.021,E:.9,M:1.4,c:4.7,u:2.6,th:2.1,Ea_s:5.3,_um:1.37}]
check(__file__, [('1','E_e',_first(Ee).subs(dE,_D*E)), ('3','ΔE',_dE3), ('4','cosθ',_cos), ('4','u の最小値',_u0),
                 ('5','v_B の大きさ',_ab(_wB)), ('5','v_A の大きさ',_ab(_wA))], vals=_V)
_W=[{dE:.031,M:2.3,c:3.1,u:1.9,Ea_s:2.9,_um:.83}, {dE:.17,M:1.4,c:4.7,u:2.6,Ea_s:5.3,_um:1.37}]
_K=lambda w: M*w.dot(w)/2
_tex=[('2 E_a',_first(Ea),dE*(1+dE/(2*M*c**2))), ('2 差',_first(Ea)-_first(Ee),dE**2/(M*c**2)),
      ('5 内積',_tou(_wA.dot(_wB)),0), ('5 運動エネルギー',_tou(_K(_wA)+_K(_wB)),M*u**2/2)]      # 名前、計算、答え
for _n,_c,_a in _tex:
    for _s in _W: assert abs(float(sp.sympify(_c-_a).subs(_s)))<1e-9*max(abs(float(sp.sympify(_c).subs(_s))),1e-3), _n
for _q in (1e-3,1e-2):                                     # 近似しない解との差は ε² の程度
    for _X,_g in ((Ee,-1),(Ea,1)): assert abs(float(_X.subs({dE:_q,M:1,c:1}))/_q-(1+_g*_q/2))<_q**2
assert sp.simplify(_wA.subs(u,_u0))==sp.zeros(2,1) and sp.simplify(_wB.subs(u,_u0)-sp.Matrix([_u0,0]))==sp.zeros(2,1)    # u=u_min：速度の交換
_s0={M:2.3,c:3.1}; _e0=2.9; _de=float(_e0-_e0**2/(2*2.3*3.1**2)); _uc=float(_u0.subs({**_s0,Ea_s:_e0}))
_fE=sp.lambdify((u,th),_dE3.subs({**_s0,E:_e0})-_de)       # 向きの走査：u<u_min では条件を満たす θ が無い
_tt=np.linspace(0,np.pi,20001)
for _r in (.3,.9,.999,1.001,1.1,3): assert (np.min(_fE(_r*_uc,_tt))<0)==(_r>1)
print('PHY-NUC-003：答えの式',len(_tex),'個と一致')
