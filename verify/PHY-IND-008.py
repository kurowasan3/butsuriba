# N43-1: solenoid end field = half (superposition), mutual inductance via reciprocity, charge independent of L
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp, quad
mu0=4e-7*np.pi; n=1000.; I=1.; a=0.02; l=1.0   # length 2l, l>>a
def Baxis(z):  # z measured from centre, finite solenoid on |z|<=l
    f=lambda zz:(zz)/np.sqrt(zz**2+a**2)
    return mu0*n*I/2*(f(z+l)-f(z-l))
print('B(centre)/(mu0 n I)=',Baxis(0)/(mu0*n*I),'  B(end)/(mu0 n I)=',Baxis(l)/(mu0*n*I))
# small coil Y: N turns, area s at centre/end: M = N s B/I
N=50; s=1e-5
MP=N*s*Baxis(0)/I; ME=N*s*Baxis(l)/I
print('M_P/(mu0 n N s)=',MP/(mu0*n*N*s),' M_E/(mu0 n N s)=',ME/(mu0*n*N*s))
# reciprocity check: flux linkage of solenoid X due to a small dipole (Y) at centre, computed directly:
# dipole moment m = N s iY; flux through a loop of radius a at axial distance z from dipole:
# Phi(z) = mu0 m a^2 /(2 (a^2+z^2)^{3/2})  (vector potential result)
iY=1.0; mdip=N*s*iY
Phi=lambda z: mu0*mdip*a**2/(2*(a**2+z**2)**1.5)
for zc,name,Mx in [(0.0,'P',MP),(l,'E',ME)]:
    link=quad(lambda zp: n*Phi(zp-zc),-l,l,limit=400,points=[zc])[0]
    print(name,'direct linkage/iY =',link/iY,'  M from B(axis) =',Mx)
# charge through R with self inductance L when Y (current i0) pulled from P to far away
L=0.05; R=2.0; i0=3.0
def Mt(t):  # some smooth pulling profile from P (t=0) outward over 0.01 s
    zc=l*3*(t/0.01)**2 if t<0.01 else 3*l
    return N*s*Baxis(zc)/1.0 if True else 0
def rhs(t,y):
    h=1e-7; dM=(Mt(t+h)-Mt(t-h))/(2*h)
    I_,q=y; return [(-dM*i0-R*I_)/L, I_]
sol=solve_ivp(rhs,[0,0.5],[0,0],max_step=1e-5,rtol=1e-9,atol=1e-14)
print('charge num',sol.y[1,-1],'  expected (M_P - M_far) i0/R =',(MP-Mt(1.0))*i0/R,' ~ mu0 n N s i0/R =',mu0*n*N*s*i0/R)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*(abs(float(b)) or 1)
_mu,_n,_I,_a,_l,_N,_s,_x=sp.symbols('mu_0 n I a l N s x',positive=True)
# 中心軸上の磁場：1巻きの輪の磁場 μ0 I a^2/(2(a^2+x^2)^{3/2}) を、長さ 2l の範囲で足して l→∞
_F=_x/sp.sqrt(_x**2+_a**2); assert sp.simplify(_F.diff(_x)-_a**2/(_x**2+_a**2)**sp.Rational(3,2))==0
_sum=lambda p,q: sp.limit(_mu*_n*_I/2*(_F.subs(_x,q)-_F.subs(_x,p)),_l,sp.oo)
_BP=_sum(-_l,_l); _BE=_sum(-2*_l,0); _MP=_N*_s*_BP/_I; _ME=_N*_s*_BE/_I
_vals=[{_mu:1.3,_n:7.1,_I:.83,_N:5.2,_s:.037}, {_mu:.46,_n:2.9,_I:2.4,_N:11.3,_s:.21}]
check(__file__, [('1','Pでの磁束密度',_BP), ('1','EはPの何倍か',sp.simplify(_BE/_BP)), ('2','M_P',_MP), ('2','M_E',_ME)], vals=_vals)
# (3) X の回路 L dI/dt + R I = M_P k の十分後、(4) 回路の式を時間で足す：R Q = (M の減り) i0（L の項は初めと終わりの電流が 0 なので消える）
_t,_L,_R,_k,_i0=sp.symbols('t L R k i_0',positive=True); _X=sp.Function('X')
_i3=sp.limit(sp.dsolve(sp.Eq(_L*_X(_t).diff(_t)+_R*_X(_t),_MP*_k),_X(_t),ics={_X(0):0}).rhs,_t,sp.oo)
_Q=_MP*_i0/_R; _Q2=(_MP-_ME)*_i0/_R
for _d,_r,_kk,_ii in zip(_vals,(2.3,.71),(1.9,.38),(.57,3.3)):
    _m={**_d,_R:_r,_k:_kk,_i0:_ii}; _c=_d[_mu]*_d[_n]*_d[_N]*_d[_s]
    assert _ok(_i3.subs(_m),_c*_kk/_r) and _ok(_Q.subs(_m),_c*_ii/_r) and _ok(_Q2.subs(_m),_c*_ii/(2*_r))
# 数値：有限の長さ（l=50a）なので 1e-3 で比べる
_c=mu0*n*N*s
for _z,_M in ((0.,_c),(l,_c/2)):
    assert _ok(quad(lambda zp: n*Phi(zp-_z),-l,l,limit=400,points=[_z])[0],_M,1e-3)      # Y の磁場が X の各巻線を貫く磁束の和
assert _ok(sol.y[1,-1],_c*i0/R,1e-3)
def _sim(ze,Lx):      # Y を P から ze まで 0.01 s で動かしたときの電気量（自己インダクタンス Lx）
    M_=lambda t: N*s*Baxis(ze*min(t/.01,1.)**2)
    f=lambda t,y: [(-(M_(t+1e-7)-M_(t-1e-7))/2e-7*i0-R*y[0])/Lx,y[0]]
    p=solve_ivp(f,[0,.01],[0,0],max_step=2e-5,rtol=1e-9,atol=1e-14)
    return p.y[1,-1]+Lx*p.y[0,-1]/R                       # 止めた後は、残りの電流が時定数 Lx/R で減るだけ
for _Lx in (.05,.008): assert _ok(_sim(l,_Lx),_c*i0/(2*R),1e-3) and _ok(_sim(3*l,_Lx),_c*i0/R,1e-3)
