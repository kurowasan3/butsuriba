# N55-1 betatron with core field: orbit radius R=a sqrt(beta-1), energy bookkeeping
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
a,beta,Bo,r,e,m,Bf,tau,t=sp.symbols('a beta B_o r e m B_f tau t',positive=True)
Phi=sp.pi*a**2*beta*Bo+sp.pi*(r**2-a**2)*Bo
R=sp.solve(sp.Eq(Phi,2*sp.pi*r**2*Bo),r); print('R=',R)
Rv=a*sp.sqrt(beta-1)
# energy check with linear ramp Bo=Bf t/tau
emf=sp.diff(Phi.subs(r,Rv).subs(Bo,Bf*t/tau),t); print('emf per turn',sp.simplify(emf))
N=sp.integrate(e*Bf*t/tau/(2*sp.pi*m),(t,0,tau)); print('N=',N)
K=(e*Bf*Rv)**2/(2*m); print('N*e*emf - K =',sp.simplify(N*e*emf-K))
# numeric: full 2D integration of electron in field Bz(r,t)=f(t)*(beta*B0 if r<a else B0) with induced E_phi(r)=-(1/2pi r) dPhi/dt
an,betan,Bfn,taun=0.05,5.0,0.02,2e-6
me,ee=9.11e-31,1.602e-19
Rn=an*np.sqrt(betan-1)
def Bz(rr,tt): return Bfn*tt/taun*(betan if rr<an else 1.0)
def dPhi(rr): # dPhi/dt within radius rr (rr>a)
    return np.pi*(an**2*betan+(rr**2-an**2))*Bfn/taun
def f(tt,s):
    x,y,vx,vy=s; rr=np.hypot(x,y)
    Ephi=-dPhi(rr)/(2*np.pi*rr)
    Ex,Ey=-Ephi*y/rr, Ephi*x/rr
    b=Bz(rr,tt)
    ax=(-ee/me)*(Ex+vy*b); ay=(-ee/me)*(Ey-vx*b)
    return [vx,vy,ax,ay]
t0=taun*0.1; v0=ee*Bz(Rn,t0)*Rn/me
# electron with B along +z rotates counterclockwise -> start at (R,0) moving +y
sol=solve_ivp(f,[t0,taun],[Rn,0,0,v0],rtol=1e-10,atol=1e-14,max_step=1e-10)
rr=np.hypot(sol.y[0],sol.y[1]); print('R',Rn,'r min/max',rr.min(),rr.max())
vend=np.hypot(sol.y[2,-1],sol.y[3,-1]); print('v end',vend,'expected',ee*Bfn*Rn/me)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*(abs(float(b)) or 1)
_B,_D,_T,_V=sp.symbols('B Delta T V',positive=True)     # 採点器は ΔB を Δ×B、Δt を Δ×t と読むので、同じ値になるように渡す
_Ph=Phi.subs(Bo,_B); _E=Phi.subs(Bo,_D*_B)/(_D*t)/(2*sp.pi*r)          # 2πr E = ΔΦ/Δt
_p=m*sp.solve(sp.Eq(m*_V**2/r,e*_V*_B),_V)[0]                         # 円運動の運動方程式
_r=sp.solve(sp.Eq(_p.subs(_B,_D*_B),e*_E*_D*t),r)[0]                  # 運動量の増加 = 誘導電場の力積（r は一定）
_vt=(_p/m).subs({r:_r,_B:Bf*t/tau})
_N=sp.integrate(_vt/(2*sp.pi*_r),(t,0,tau)); _K=m*_vt.subs(t,tau)**2/2
_t5=min(sp.solve(sp.cos(2*sp.pi*t/_T),t),key=lambda q: float(q.subs(_T,1)))   # dB/dt が初めて 0 になる時刻
_vals=[{a:.31,beta:3.7,_B:1.9,r:.83,_D:.013,t:.47,e:1.6,m:.72,Bf:2.3,tau:5.1,_T:3.4}, {a:1.2,beta:2.6,_B:.44,r:1.9,_D:.027,t:1.3,e:.58,m:2.1,Bf:.67,tau:.92,_T:.71}]
check(__file__, [('1','Φ',_Ph), ('2','E',_E), ('3','p',_p), ('3','r',_r), ('4','N',_N), ('5','加速が続くtの上限',_t5)], vals=_vals)
assert _ok(sp.solve(sp.Eq(_r,a),beta)[0],2) and _r.subs({beta:2.1,a:1})>1      # (3) r>a となるのは β>2
for _n in _vals:                                                      # (4) K は答えの文中の式と比べる
    assert _ok(_K.subs(_n),(_n[beta]-1)*_n[e]**2*_n[a]**2*_n[Bf]**2/(2*_n[m])) and _ok((_N*e*emf).subs(_n),_K.subs(_n))
# 数値積分：半径が変わらず、終わりの速さが運動量の式に合う
_f={a:an,beta:betan,Bf:Bfn,tau:taun,m:me,e:ee,t:taun}
assert _ok(rr.min(),_r.subs(_f)) and _ok(rr.max(),_r.subs(_f)) and _ok(vend,_vt.subs(_f))
