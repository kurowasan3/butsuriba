# S0303-1 verification: free piston in an infinite tube radiating sound on both sides
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
rho0,p0,gam,u,v,t,S,M,u0=sp.symbols('rho0 p0 gamma u v t S M u0',positive=True)
drho=sp.symbols('Delta_rho'); dp=sp.symbols('Delta_p')
# mass: rho0*S*v*t = (rho0+drho)*S*(v-u)*t
sol_drho=sp.solve(sp.Eq(rho0*v,(rho0+drho)*(v-u)),drho)[0]
print('drho/rho0 exact =',sp.simplify(sol_drho/rho0),' series', sp.series(sol_drho/rho0,u,0,2))
# momentum: (rho0+drho)*S*(v-u)*t*u = dp*S*t
sol_dp=sp.simplify(((rho0+sol_drho)*(v-u)*u)); print('dp =',sol_dp)
# adiabatic linear: dp = gamma p0 drho/rho0 with drho/rho0 ~ u/v
vsol=sp.solve(sp.Eq(rho0*v*u,gam*p0*u/v),v); print('v =',vsol)
# piston: M du/dt = -2 rho0 v S u
tau=M/(2*rho0*v*S)
uf=sp.Function('uu'); ode=sp.dsolve(sp.Eq(M*uf(t).diff(t),-2*rho0*v*S*uf(t)),uf(t),ics={uf(0):u0})
print('u(t) =',ode.rhs,' distance',sp.integrate(ode.rhs,(t,0,sp.oo)))
# energy in right wave: KE part
x=sp.symbols('x'); s=sp.symbols('s',positive=True)
KE=sp.integrate(sp.Rational(1,2)*rho0*S*(u0*sp.exp(-s/tau))**2*v,(s,0,sp.oo))
print('KE right =',sp.simplify(KE),'  (M u0^2/8 ?)',sp.simplify(KE-M*u0**2/8))
# PE right: (dp)^2/(2 rho0 v^2) per volume
PE=sp.integrate((rho0*v*u0*sp.exp(-s/tau))**2/(2*rho0*v**2)*S*v,(s,0,sp.oo)); print('PE right =',sp.simplify(PE))
# --- numerical: discrete mass-spring model of the air on both sides of the piston ---
# air cell: mass ma=rho0 S d, spring K=gamma p0 S/d  -> v=d sqrt(K/ma)
rho0n,p0n,gn,Sn,Mn,u0n=1.2,1.0e5,1.4,1.0e-3,2.0e-3,1.0
vn=np.sqrt(gn*p0n/rho0n); d=0.005; N=3000
ma=rho0n*Sn*d; K=gn*p0n*Sn/d
taun=Mn/(2*rho0n*vn*Sn); print('v=',vn,'tau=',taun,'distance',u0n*taun)
# index: left chain 0..N-1 (N-1 next to piston), piston, right chain
def rhs(tt,y):
    n=2*N+1; x=y[:n]; vv=y[n:]
    # displacements; springs between neighbors; far ends fixed (time short enough)
    xe=np.concatenate(([0.0],x,[0.0]))
    f=K*(xe[2:]-2*xe[1:-1]+xe[:-2])
    mass=np.full(n,ma); mass[N]=Mn
    return np.concatenate((vv,f/mass))
y0=np.zeros(2*(2*N+1)); y0[(2*N+1)+N]=u0n
Tend=min(5*taun,0.8*N*d/vn)
ts=np.linspace(0,Tend,41)
sol=solve_ivp(rhs,(0,Tend),y0,t_eval=ts,method='RK45',rtol=1e-7,atol=1e-10,max_step=d/vn*0.5)
up=sol.y[(2*N+1)+N]; xp=sol.y[N]
for k in range(0,41,8):
    print(f't/tau={ts[k]/taun:.2f}  u_sim={up[k]:.4f}  u_th={u0n*np.exp(-ts[k]/taun):.4f}  x_sim={xp[k]*1e3:.3f}mm x_th={u0n*taun*(1-np.exp(-ts[k]/taun))*1e3:.3f}mm')
# pressure profile on right at final time: dp = -K/S*(strain*d)... dp = -gamma p0 * dxi/dx
xr=sol.y[N+1:2*N+1,-1]; strain=np.diff(np.concatenate(([xp[-1]],xr)))/d
dpsim=-gn*p0n*strain
pos=(np.arange(1,N+1))*d
th=rho0n*vn*u0n*np.exp(-(Tend-pos/vn)/taun)*(pos<vn*Tend)
i=np.argmax(dpsim); print('max dp sim',dpsim.max(),'at',pos[i],' theory',rho0n*vn*u0n,'front at',vn*Tend)
for xx in [0.2,0.5,0.8]:
    j=int(xx*vn*Tend/d); print('x=',pos[j],'dp sim',dpsim[j],'th',th[j])
# energy partition at final time (dispersion-insensitive check)
n=2*N+1; X=sol.y[:n,-1]; Vv=sol.y[n:,-1]
KEr=0.5*ma*np.sum(Vv[N+1:]**2); KEl=0.5*ma*np.sum(Vv[:N]**2)
xe=np.concatenate(([0.0],X,[0.0])); dx=np.diff(xe)
PEr=0.5*K*np.sum(dx[N+1:]**2); PEl=0.5*K*np.sum(dx[:N]**2)
E0=0.5*Mn*u0n**2
print('right KE/E0',KEr/E0,'PE/E0',PEr/E0,' left KE/E0',KEl/E0,'PE/E0',PEl/E0,' piston',0.5*Mn*Vv[N]**2/E0)
# windowed average of dp vs theory (window 20 cells)
w=20
for xx in [0.2,0.5,0.8]:
    j=int(xx*vn*Tend/d); print('x=',round(pos[j],3),'dp sim(avg)',dpsim[j-w:j+w].mean(),'th(avg)',th[j-w:j+w].mean())

# 登録した答えとの照合（質量の保存・力積・断熱の式から解き直し、上の空気のばね模型の数値とも比べる）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_r,_P,_g,_u,_v,_t,_S,_M,_u0,_x,_s=sp.symbols('rho_0 p_0 gamma u v t S M u_0 x s',positive=True); _q=sp.symbols('q')
_dr=sp.solve(_r*_S*_v*_t-(_r+_q)*_S*(_v-_u)*_t,_q)[0]; _eps=sp.diff(_dr/_r,_u).subs(_u,0)*_u     # 質量の保存、u の1次
_dpR=sp.solve(_r*_S*_v*_t*_u-((_P+_q)-_P)*_S*_t,_q)[0]                                          # 右の空気：ピストンが右へ、外の空気が左へ押す
_dpL=sp.solve(_r*_S*_v*_t*_u-(_P-(_P+_q))*_S*_t,_q)[0]                                          # 左の空気：外の空気が右へ、ピストンが左へ押す
_ad=sp.diff(_P*(1+_q)**_g,_q).subs(_q,0)*_eps                                                   # 断熱変化の1次
_vs=[z for z in sp.solve(sp.Eq(_dpR,_ad),_v) if z.is_positive][0]
_k=sp.simplify(_S*(_dpR-_dpL)/_u)                                                               # 左向きの正味の力は k u
_U=sp.Function('U'); _ut=sp.dsolve(_M*_U(_t).diff(_t)+_k*_U(_t),_U(_t),ics={_U(0):_u0}).rhs     # M du/dt=−ku
_D=sp.integrate(_ut,(_t,0,sp.oo)); _us=_ut.subs(_t,_s)
_K=sp.integrate(_r*_S*_us**2/2*_v,(_s,0,sp.oo)); _W=sp.integrate(_dpR.subs(_u,_ut)*_S*_ut,(_t,0,sp.oo))
_E=sp.integrate(sp.integrate(_g*_P*_q,(_q,0,_us/_v))*_S*_v,(_s,0,sp.oo))                        # 圧縮で蓄えたエネルギー：∫(p−p₀)dε
_f=lambda z:z.subs(_v,_vs)
_sets=[{_r:1.3,_P:2.9,_g:1.37,_u:.037,_v:1.71,_S:.63,_M:2.3,_u0:.041},{_r:.77,_P:1.9,_g:1.61,_u:.013,_v:2.3,_S:1.9,_M:.83,_u0:.029}]
check(__file__, [('1','Δρ/ρ_0',_eps),('1','Δp',_dpR),('1','v',_vs),('3','D',_f(_D)),('5','K',_f(_K)),('5','W',_f(_W))], vals=_sets)
_dpx=_f(_dpR.subs(_u,_ut.subs(_t,_t-_x/_v)))                                                    # (4) 時刻 t−x/v にピストンを出た波
_tab=[]
for _c in _sets:
    r_,P_,g_,S_,M_,U_,u_,v_=[_c[z] for z in (_r,_P,_g,_S,_M,_u0,_u,_v)]; T_=M_/(2*S_*np.sqrt(g_*P_*r_)); V_=np.sqrt(g_*P_/r_); tt=1.7*T_; xx=.6*V_*tt
    N_=lambda z,**k: float(z.subs({_t:tt,_x:k.get('x',xx)}).subs(_c))
    _tab+=[('2 左の圧力の変化',N_(_dpL),-r_*v_*u_),('3 u(t)',N_(_f(_ut)),U_*np.exp(-tt/T_)),('3 τ',N_(_f(_M/_k)),T_),
           ('4 Δp(x)',N_(_dpx),r_*V_*U_*np.exp(-(tt-xx/V_)/T_)),('4 最大値',N_(_dpx,x=V_*tt),r_*V_*U_),('4 最大値の別の形',N_(_dpx,x=V_*tt),U_*np.sqrt(g_*P_*r_)),
           ('5 W−K',N_(_f(_W-_K)),M_*U_**2/8),('5 圧縮のエネルギー',N_(_f(_E)),M_*U_**2/8)]
    assert np.all(np.diff([N_(_dpx,x=z*V_*tt) for z in np.linspace(.001,.999,40)])>0)           # 波面に近いほど大きい
_tab=[z+(1e-9,) for z in _tab]
# 上の数値計算（空気を質点とばねに分けた模型）とも比べる
_D0=Mn*u0n/(2*Sn*np.sqrt(gn*p0n*rho0n))
_tab+=[('数値 u(τ)',up[8],u0n*np.exp(-1),.005),('数値 移動距離',xp[-1]/(1-np.exp(-5)),_D0,.005),('数値 K',KEr,Mn*u0n**2/8,.005),('数値 圧縮のエネルギー',PEr,Mn*u0n**2/8,.005)]
_j=int(.8*vn*Tend/d); _tab+=[('数値 Δp（波の山谷をならす）',dpsim[_j-w:_j+w].mean(),(rho0n*vn*u0n*np.exp(-(Tend-pos/vn)/taun))[_j-w:_j+w].mean(),.01)]
for _n,_p,_a,_e in _tab: assert abs(_p-_a)<=_e*abs(_a), (_n,_p,_a)
print('PHY-SND-020：記述の式',len(_tab),'個と一致')
