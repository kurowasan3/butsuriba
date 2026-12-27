# T20201-1: puck on frictionless table tied through hole to hanging mass M
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,M,g,A,r,a=sp.symbols('m M g A r a',positive=True)
U=2*m*A**2/r**2+M*g*r     # effective potential (KE of rotation + PE of hanging mass, const dropped)
r0=sp.solve(sp.diff(U,r),r)[0]; print('r0=',r0, ' check (4mA^2/Mg)^(1/3):',sp.simplify(r0**3-4*m*A**2/(M*g)))
print('U\'\'(r0)=',sp.simplify(sp.diff(U,r,2).subs(r,r0)*r0/(M*g)),'* Mg/r0')
Emin=sp.simplify(U.subs(r,r0)); print('Emin=',Emin, sp.simplify(Emin/(M*g*r0)))
wr2=sp.simplify(sp.diff(U,r,2).subs(r,r0)/(m+M)); wphi2=sp.simplify((2*A/r0**2)**2)
print('wr^2/wphi^2=',sp.simplify(wr2/wphi2)); print('wphi^2*r0/g=',sp.simplify(wphi2*r0/g))
# launch at r=a with tangential speed v=2 sqrt(ga), M=m
v=2*sp.sqrt(g*a); Av=a*v/2
E0=sp.Rational(1,2)*m*v**2+m*g*a
rr=sp.symbols('rr',positive=True)
print('turning pts:',sp.solve(sp.Eq(2*m*Av**2/rr**2+m*g*rr,E0),rr))
# tension formula T = M(g + rddot), rddot=(4mA^2/r^3 - Mg)/(m+M)
for R_ in [a,a*(1+sp.sqrt(3))]:
    rdd=(4*m*Av**2/R_**3-m*g)/(2*m); print('r=',R_,' rddot/g=',sp.nsimplify(sp.simplify(rdd/g)),float(rdd/g),' T/mg=',float(sp.simplify(m*(g+rdd)/(m*g))))
# speed at outer point
rmax=a*(1+sp.sqrt(3)); vmax_t=sp.simplify(2*Av/rmax); print('speed at rmax:',vmax_t, sp.simplify(vmax_t/sp.sqrt(g*a)))
# numeric simulation in polar coords with constraint: (m+M) r'' = m r phi'^2 - M g ; (r^2 phi')'=0
gv,av,mv,Mv=9.8,1.0,1.0,1.0
def rhs(t,y):
    R,Rd,ph,phd=y
    return [Rd,(mv*R*phd**2-Mv*gv)/(mv+Mv),phd,-2*Rd*phd/R]
y0=[av,0,0,2*np.sqrt(gv*av)/av]
s=solve_ivp(rhs,[0,10],y0,max_step=1e-3,rtol=1e-11,atol=1e-12)
print('numeric rmax=',s.y[0].max(),' pred',1+np.sqrt(3),' rmin=',s.y[0].min())
Rdd=(mv*s.y[0]*s.y[3]**2-Mv*gv)/(mv+Mv); T=Mv*(gv+Rdd); print('min tension/mg',T.min()/(mv*gv),' max',T.max()/(mv*gv))
# check: tension acting on puck: m(r''-r phi'^2) = -T
print('consistency',np.max(np.abs(mv*(Rdd-s.y[0]*s.y[3]**2)+T)))
# small oscillation period check, M=2m -> wr=wphi
Mv=2.0; Av_=0.7; r0v=(4*mv*Av_**2/(Mv*gv))**(1/3)
y0=[r0v*1.01,0,0,2*Av_/(r0v*1.01)**2]
s=solve_ivp(rhs,[0,30],y0,max_step=1e-3,rtol=1e-11,atol=1e-12,dense_output=True)
t=np.linspace(0,30,300001); R=s.sol(t)[0]
# radial period from successive maxima
from scipy.signal import argrelmax
idx=argrelmax(R)[0]; Tr=np.mean(np.diff(t[idx])); Tphi=2*np.pi/(2*Av_/r0v**2)
print('M=2m: Tr=',Tr,' Tphi=',Tphi)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_u,_T,_d,_A0,_g=sp.symbols('u _T _d A_0 _g',positive=True)
_w=2*A/r**2                                                  # 面積速度 A = r^2 φ'/2
_KP=m*(_u**2+(r*_w)**2)/2; _E=_KP+M*_u**2/2+M*g*r            # Q は r だけ高い所にあり、速さは u
_s=sp.solve([sp.Eq(m*(_d-r*_w**2),-_T),sp.Eq(M*_d,_T-M*g)],[_d,_T],dict=True)[0]      # P の動径方向と Q の運動方程式（_d = r の加速度）
_dd,_Ts=_s[_d],_s[_T]
_r0=sp.solve(sp.Eq(m*r*_w**2,M*g),r)[0]                      # 等速円運動
_wr=sp.sqrt(sp.simplify(-sp.diff(_dd,r).subs(r,_r0)))        # つり合いのまわりの復元力
_rat=sp.simplify(_w.subs(r,_r0)/_wr)                         # T_r/T_φ = ω_φ/ω_r
_mu=sp.symbols('_mu',positive=True); _Mm=sp.solve(sp.Eq(_rat.subs(M,_mu*m)**2,1),_mu)[0]
_A5=a*(2*sp.sqrt(g*a))/2; _E5=_E.subs({M:m,_u:0,A:_A5})      # (5) M=m
_rm=max(sp.solve(sp.Eq(_E5,_E5.subs(r,a)),r),key=lambda z: float(z.subs(a,1)))
_vP=sp.sqrt(2*_KP.subs({_u:0,A:_A5,r:_rm})/m); _T5=_Ts.subs({M:m,A:_A5})
_vals=[{m:.7,M:1.9,g:9.8,r:.63,_u:.41,A:.37,_A0:.37,a:.55}, {m:1.6,M:.45,g:9.8,r:1.4,_u:1.2,A:.92,_A0:.92,a:1.3}]
check(__file__, [('2','E',_E), ('3','r_0',_r0), ('3','E',_E.subs({_u:0,r:_r0})), ('4','T_r/T_φ',_rat), ('4','M/m',_Mm),
                 ('5','r_max',_rm), ('5','P の速さ',_vP), ('5','張力の最小値',_T5.subs(r,_rm))], vals=_vals)
_tex=[('1 P の運動エネルギー',_KP,m*_u**2/2+2*m*A**2/r**2), ('5 張力',_Ts,m*M/(m+M)*(g+4*A**2/r**3)),
      ('3 E=3Mgr0/2',_E.subs({_u:0,r:_r0}),sp.Rational(3,2)*M*g*_r0)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _v in _vals:                         # E は u=0, r=r0 で最小、張力は r とともに減る（最小は r_max）
    assert sp.diff(_E,r,2).subs(_v)>0 and sp.diff(_Ts,r).subs(_v)<0 and _T5.subs(r,_rm).subs(_v)>0
_n5={m:1,g:gv,a:av}                                          # 数値積分
assert _ok(T.min(),_T5.subs(r,_rm).subs(_n5),1e-5) and _ok(Tr/Tphi,_rat.subs({m:1,M:2}),1e-3)
Mv=1.0; _ev=lambda tt,y: y[1]
_ev.terminal=True; _ev.direction=-1
_so=solve_ivp(rhs,[0,10],[av,0,0,2*np.sqrt(gv*av)/av],events=_ev,rtol=1e-11,atol=1e-12)
_y=_so.y_events[0][-1]; assert _ok(_y[0],_rm.subs(_n5)) and _ok(_y[0]*_y[3],_vP.subs(_n5))
Mv=.6; _Av=.7; _r=(4*_Av**2/(Mv*gv))**(1/3)*1.001            # M=0.6m の微小振動の周期
_so=solve_ivp(rhs,[0,10],[_r,-1e-12,0,2*_Av/_r**2],events=_ev,rtol=1e-11,atol=1e-13)
_nr={m:1,M:Mv,g:gv,A:_Av}; assert _ok(_so.t_events[0][-1]/float((2*sp.pi/_w.subs(r,_r0)).subs(_nr)),_rat.subs(_nr),1e-4)
