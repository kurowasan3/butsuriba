# T20213-1: ray-optics trap; small-angle force per ray, lens equivalence, 2-beam equilibrium under gravity
import sympy as sp, numpy as np
from scipy.optimize import fsolve
n,r,b,P,c=sp.symbols('n r b P c',positive=True)
th=sp.asin(b/r); ph=sp.asin(b/(n*r))
delta=2*(th-ph)
print('delta series:',sp.series(delta,b,0,3))       # 2(n-1)b/(n r)
f=n*r/(2*(n-1)); print('b/f =',sp.simplify(b/f))
# exact force per ray (vector): Delta p = p_out - p_in, magnitude 2 p sin(delta/2)
def ray_force(O, F0, u, Pw, nn, rr, cc):
    # beam line through F0 with unit dir u; sphere centre O. returns force on sphere
    w=O-F0; perp=w-np.dot(w,u)*u      # vector from line to O (perpendicular)
    bb=np.linalg.norm(perp)
    if bb<1e-30: return np.zeros(2)
    dl=2*(np.arcsin(bb/rr)-np.arcsin(bb/(nn*rr)))
    e=-perp/bb   # unit from O toward the line
    # outgoing direction rotated toward O (away from e side): p_out = cos dl u - sin dl e
    pin=Pw/cc*u; pout=Pw/cc*(np.cos(dl)*u-np.sin(dl)*e)
    return -(pout-pin)
nn=1.5; rr=2e-6; rho=1.05e3; Pw=10e-3; al=np.radians(30); beta=0.5; G=9.8; cc=3.0e8
M=4/3*np.pi*rr**3*rho; W=M*G
u1=np.array([np.sin(al),np.cos(al)]); u2=np.array([-np.sin(al),np.cos(al)])
F0=np.zeros(2)
def net(x):
    O=np.array(x)
    return ray_force(O,F0,u1,Pw,nn,rr,cc)+ray_force(O,F0,u2,beta*Pw,nn,rr,cc)+np.array([0,-W])
sol=fsolve(lambda z: net(np.array(z)*1e-6)/W,[0,-0.1],xtol=1e-13)*1e-6
k1=2*(nn-1)*Pw/(nn*cc*rr); k2=beta*k1
d1=W/(2*k1*np.sin(al)); d2=W/(2*k2*np.sin(al))
xa=(d1-d2)/(2*np.cos(al)); ya=-(d1+d2)/(2*np.sin(al))
print('M=',M,'Mg=',W,'k1=',k1)
print('numeric eq:',sol,' analytic:',xa,ya)
print('d1,d2 (um)=',d1*1e6,d2*1e6,' F per beam',W/(2*np.sin(al)))
# check each force magnitude equal
O=sol; print('|F1|,|F2|=',np.linalg.norm(ray_force(O,F0,u1,Pw,nn,rr,cc)),np.linalg.norm(ray_force(O,F0,u2,beta*Pw,nn,rr,cc)))
# stiffness ratio for equal beams: kx=2k cos^2, ky=2k sin^2 -> Tx/Ty=tan(alpha)
def Fx(dx,dy,bt=1.0):
    O=np.array([dx,dy]); return ray_force(O,F0,u1,Pw,nn,rr,cc)+ray_force(O,F0,u2,bt*Pw,nn,rr,cc)
h=1e-9
kx=-(Fx(h,0)[0]-Fx(-h,0)[0])/(2*h); ky=-(Fx(0,h)[1]-Fx(0,-h)[1])/(2*h)
print('kx/(2k cos^2)=',kx/(2*k1*np.cos(al)**2),' ky/(2k sin^2)=',ky/(2*k1*np.sin(al)**2),' Tx/Ty=',np.sqrt(ky/kx),' tan=',np.tan(al))
# --- with the parallel (2nd-order) component of Delta p removed, the analytic result should be reproduced
def ray_force_perp(O,F0,u,Pw,nn,rr,cc):
    Fv=ray_force(O,F0,u,Pw,nn,rr,cc); return Fv-np.dot(Fv,u)*u
def net2(x):
    O=np.array(x)
    return ray_force_perp(O,F0,u1,Pw,nn,rr,cc)+ray_force_perp(O,F0,u2,beta*Pw,nn,rr,cc)+np.array([0,-W])
sol2=fsolve(lambda z: net2(np.array(z)*1e-6)/W,[0,-0.1],xtol=1e-13)*1e-6
print('perp-only numeric eq:',sol2,' analytic:',xa,ya, ' rel.diff',(sol2-np.array([xa,ya]))/np.array([xa,ya]))
print('relative size of neglected axial part ~ delta/2 =',(nn-1)*d1/(nn*rr))

# ---- new (5): validity condition and n<1 instability ----
Ms,gs,cs,Ps,bt,al_s,rs,ns=sp.symbols('M g c P beta alpha r n',positive=True)
d2s=ns*Ms*gs*cs*rs/(4*bt*(ns-1)*Ps*sp.sin(al_s))
print('d2/r =',sp.simplify(d2s/rs),' (r cancels)')
print('numeric RHS nMgc/(4 beta (n-1) P) =',nn*W*cc/(4*beta*(nn-1)*Pw),' vs sin30 =',np.sin(al))
# n<1: exact-ray model gives force away from beam; equilibrium (if any) unstable
nb=0.75
def F_tot(O,nnv,bt=1.0):
    return ray_force(O,F0,u1,Pw,nnv,rr,cc)+ray_force(O,F0,u2,bt*Pw,nnv,rr,cc)
O_test=np.array([0.0,-3e-8])
Fd=ray_force(O_test,F0,u1,Pw,nb,rr,cc); perp=O_test-np.dot(O_test,u1)*u1
print('n<1: force . (unit vector line->O) =',np.dot(Fd,perp/np.linalg.norm(perp)),'(>0 means pushed away from beam)')
kb=2*(nb-1)*Pw/(nb*cc*rr)
# find equilibrium above F (O above both beams) and check stiffness signs numerically
sol3=fsolve(lambda z: (F_tot(np.array(z)*1e-6,nb)+np.array([0,-W]))/W,[0,0.05],xtol=1e-13)*1e-6
print('n<1 equilibrium:',sol3,' residual',F_tot(sol3,nb)+np.array([0,-W]))
hh=1e-9
kxn=-(F_tot(sol3+np.array([hh,0]),nb)[0]-F_tot(sol3-np.array([hh,0]),nb)[0])/(2*hh)
kyn=-(F_tot(sol3+np.array([0,hh]),nb)[1]-F_tot(sol3-np.array([0,hh]),nb)[1])/(2*hh)
print('n<1 stiffness kx,ky (negative => unstable):',kxn,kyn,' predicted',2*kb*np.cos(al)**2,2*kb*np.sin(al)**2)

# 登録した答えとの照合（δ は屈折の法則、力は運動量の変化、位置と周期は力の式から解く）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_n,_r,_b,_P,_c,_M,_g,_al,_be=sp.symbols('n r b P c M g alpha beta',positive=True); _x,_y=sp.symbols('x y',real=True)
_dl=sp.diff(2*(sp.asin(_b/_r)-sp.asin(_b/(_n*_r))),_b).subs(_b,0)*_b      # δ の1次（入口と出口で θ−φ ずつ）
_k=sp.simplify(_P/_c*_dl/_b)                                              # 力＝P/c·δ、F=k b
_u=[sp.Matrix([sp.sin(_al),sp.cos(_al)]),sp.Matrix([-sp.sin(_al),sp.cos(_al)])]; _O=sp.Matrix([_x,_y])
_f=lambda i,bt: -(_k*bt)*(_O-_O.dot(_u[i])*_u[i])                         # O から光線（F を通る直線）へ下ろした垂線の向き
_tot=lambda bt: _f(0,1)+_f(1,bt)-sp.Matrix([0,_M*_g])
_J=sp.simplify(-_tot(1).jacobian(_O)); assert _J[0,1]==_J[1,0]==0          # β=1 の復元力の係数
_Ty,_Tx=[2*sp.pi*sp.sqrt(_M/_J[i,i]) for i in (1,0)]
_eq=sp.solve(list(_tot(_be)),[_x,_y],dict=True)[0]
_sets=[{_n:1.37,_r:.83,_b:.0021,_P:710.,_c:1.9,_M:.47,_g:1.3,_al:.61,_be:.43},{_n:1.71,_r:1.6,_b:.0013,_P:930.,_c:.77,_M:1.21,_g:.9,_al:1.07,_be:.81}]
_at=lambda i,s,bt: np.array(_f(i,bt).subs(_eq).subs(s).evalf(),float).ravel()
_f1,_f2=[(lambda i,bt:lambda s: np.linalg.norm(_at(i,next(q for q in _sets if q[_n]==s[_n]),bt if bt==1 else s[_be])))(i,bt) for i,bt in ((0,1),(1,0))]
check(__file__, [('1','δ',_dl),('1','f',_b/_dl),('2','F',_k*_b),('3','T_y',_Ty),('3','T_x/T_y',_Tx/_Ty),('4','f_1',_f1),('4','f_2',_f2)], vals=_sets)
def _ray(O,u,Pc,nn,rr):                                                   # 近似なし：屈折の法則（ベクトル）で光線を追う
    def ref(d,m,q): ci=-d@m; return q*d+(q*ci-np.sqrt(1-q*q*(1-ci*ci)))*m  # m は入射側を向く法線
    p=O@u*u; p=p-np.sqrt(rr**2-(p-O)@(p-O))*u; d=ref(u,(p-O)/rr,1/nn); p2=p-2*((p-O)@d)*d
    return Pc*(u-ref(d,-(p2-O)/rr,nn))
_tex=[]
for _s in _sets:
    _q={k.name:v for k,v in _s.items()}; _nn,_rr,_Pc,_A,_bt,_W=_q['n'],_q['r'],_q['P']/_q['c'],_q['alpha'],_q['beta'],_q['M']*_q['g']
    _un=[np.array([np.sin(_A),np.cos(_A)]),np.array([-np.sin(_A),np.cos(_A)])]
    _X=np.array([float(_eq[w].subs(_s)) for w in (_x,_y)]); _d=[np.linalg.norm(_X-_X@w*w) for w in _un]
    _D1=_nn*_W*_rr/(4*(_nn-1)*_Pc*np.sin(_A)); _z=_nn*_W*_rr/(8*_bt*(_nn-1)*_Pc*np.sin(_A))      # 答えの式
    _tex+=[('4 d1',_d[0],_D1,1e-9),('4 d2',_d[1],_D1/_bt,1e-9),('4 x',_X[0],-(1-_bt)*_z/np.cos(_A),1e-9),('4 y',_X[1],-(1+_bt)*_z/np.sin(_A),1e-9),
           ('5 sinα の下限の目安',_d[1]/_rr*np.sin(_A),_nn*_W/(4*_bt*(_nn-1)*_Pc),1e-9)]
    _F=lambda O,nn=_nn,bt=_bt: _ray(O,_un[0],_Pc,nn,_rr)+_ray(O,_un[1],bt*_Pc,nn,_rr)
    _Z=fsolve(lambda w:(_F(w*_rr*1e-3)-[0,_W])/_W,_X/_rr*1e3,xtol=1e-12)*_rr*1e-3
    assert np.linalg.norm(_Z-_X)<.02*np.linalg.norm(_X), (_Z,_X)          # 光線に平行な成分も入れたつり合いとの差は d/r 程度
    for _nm,_sg in ((_nn,1),(1/_nn,-1)):                                  # n>1 と n<1
        _O1=np.array([0,-1e-4*_rr]); _pp=-(_O1-_O1@_un[0]*_un[0]); assert _sg*(_ray(_O1,_un[0],_Pc,_nm,_rr)@_pp)>0       # 引き寄せる／遠ざける
        _e=1e-5*_rr; _kk=2*(_nm-1)*_Pc/(_nm*_rr)
        _tex+=[('5 ΔFx の係数',(_F(np.array([_e,0]),_nm,1)-_F(np.array([-_e,0]),_nm,1))[0]/(2*_e),-2*_kk*np.cos(_A)**2,1e-6),
               ('5 ΔFy の係数',(_F(np.array([0,_e]),_nm,1)-_F(np.array([0,-_e]),_nm,1))[1]/(2*_e),-2*_kk*np.sin(_A)**2,1e-6)]
for _m,_p,_w,_t in _tex: assert abs(_p-_w)<=_t*abs(_w), (_m,_p,_w)
print('PHY-PHO-009：記述の式',len(_tex),'個と一致')
