# Q181-1 self-excited Faraday disk dynamo
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
B0,mu,n,r,R,w,I,tau,L,J=sp.symbols('B0 mu0 n r R omega I tau L J',real=True)
Isol=sp.solve(sp.Eq((B0+mu*n*I)*w*r**2/2,I*R),I)[0]; print('I(w)=',sp.simplify(Isol))
wc=2*R/(mu*n*r**2); print('wc',wc)
print('w->-oo I:',sp.limit(Isol.subs({B0:1,mu:1,n:1,r:1,R:1}),w,-sp.oo), ' field total:',sp.limit((B0+mu*n*Isol).subs({mu:1,n:1,r:1,R:1}),w,-sp.oo))
# constant torque, B0=0: tau = mu n I^2 r^2/2 ; emf: mu n I w r^2/2 = I R
sol=sp.solve([sp.Eq(tau,mu*n*I**2*r**2/2),sp.Eq(mu*n*I*w*r**2/2,I*R)],[I,w],dict=True); print(sol)
# energy check
Iv=sp.sqrt(2*tau/(mu*n*r**2)); print('power check',sp.simplify(tau*wc-Iv**2*R))
# with B0: torque tau = (B0+mu n I) I r^2/2, emf (B0+mu n I) w r^2/2 = I R  -> w as function of tau
# numeric dynamics: J dw/dt = tau - (B0+mu n I) I r^2/2 ; L dI/dt = (B0+mu n I) w r^2/2 - I R
p=dict(B0=5e-5,mu=4e-7*np.pi,n=1e4,r=0.1,R=0.05,L=0.02,J=0.05,tau=2.0)
mu_n=p['mu']*p['n']; wcv=2*p['R']/(mu_n*p['r']**2)
def f(t,y):
    om,Ii=y; Bt=p['B0']+mu_n*Ii
    return [(p['tau']-Bt*Ii*p['r']**2/2)/p['J'], (Bt*om*p['r']**2/2-Ii*p['R'])/p['L']]
so=solve_ivp(f,[0,400],[0.0,0.0],rtol=1e-10,atol=1e-12,method='LSODA')
print('final omega',so.y[0,-1],' wc',wcv,' final I',so.y[1,-1],' I(B0=0 theory)',np.sqrt(2*p['tau']/(mu_n*p['r']**2)))
# fixed omega below wc: I formula numeric
for om in [0.5*wcv,-0.5*wcv,-50*wcv]:
    print(om/wcv, p['B0']*om*p['r']**2/(2*p['R']-mu_n*om*p['r']**2), ' -B0/mu n=',-p['B0']/mu_n)
# --- dynamics: with constant torque and no friction the (omega,I) system oscillates around the steady state;
# time-average of omega over a long time equals wc (d lnI/dt = (mu n r^2/2L)(omega-wc) when B0->0)
p['B0']=1e-9
so=solve_ivp(f,[0,4000],[0.0,0.0],rtol=1e-11,atol=1e-14,method='LSODA',dense_output=True)
tt=np.linspace(1000,4000,600001); om=so.sol(tt)[0]; Ii=so.sol(tt)[1]
print('time-avg omega',np.mean(om),' wc',wcv,'  mean torque-current check <I^2>', np.mean(Ii**2), ' 2tau/(mu n r^2)=',2*p['tau']/(mu_n*p['r']**2))
# with viscous friction the motion converges to a steady state (here torque balance includes friction)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{B0:.63,mu:.8,n:1.7,r:.9,R:2.1,w:1.3,tau:.74}, {B0:1.4,mu:.35,n:2.6,r:1.2,R:1.5,w:.9,tau:2.3}]    # ω<ω_c
_wc=sp.solve(sp.denom(sp.together(Isol)),w)[0]              # 一定の電流が限りなく大きくなる角速度
for _s in _vals: assert _s[w]<float(_wc.subs(_s))
_pos={_c:sp.Symbol(_c.name,positive=True) for _c in (B0,mu,n,r,R,w)}; _back={_v:_c for _c,_v in _pos.items()}
_Im=Isol.subs(w,-w)                                          # 負の向き（w は角速度の大きさ）
_Il=sp.limit(_Im.subs(_pos),_pos[w],sp.oo); _Bl=sp.limit(sp.simplify((B0+mu*n*_Im).subs(_pos)),_pos[w],sp.oo)
_I3=sp.Abs(sol[0][I]); _w3=sol[0][w]
check(__file__, [('1','I',Isol), ('1','ω_c',_wc), ('2','電流の大きさ',sp.Abs(_Im)), ('2','磁束密度の極限',_Bl), ('3','|I|',_I3)], vals=_vals)
_tex=[('2 I lim',_Il.subs(_back),-B0/(mu*n)), ('3 omega',_w3,2*R/(mu*n*r**2)), ('3 power',R*_I3**2,tau*_wc)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
# (4) B0=0 の連立方程式を数値積分し、ω=ω_c を下向きに横切る時刻から次に横切る時刻までの1周期で平均する
p['B0']=0; _n={mu:p['mu'],n:p['n'],r:p['r'],R:p['R'],tau:p['tau']}; _wn,_In=float(_w3.subs(_n)),float(_I3.subs(_n))
for _c in (1.3,2.5):
    _ev=lambda t,y: y[0]-_wn
    _ev.direction=-1
    _s=solve_ivp(lambda t,y: [*f(t,y[:2]),y[0]/_wn,(y[1]/_In)**2],[0,60],[.7*_wn,_c*_In,0,0],events=_ev,rtol=1e-11,atol=1e-10,method='LSODA')
    _t,_y=_s.t_events[0],_s.y_events[0]; assert len(_t)>=2 and _ok(_y[-1][1],_y[-2][1],1e-5)
    _T=_t[-1]-_t[-2]; _mw=(_y[-1][2]-_y[-2][2])/_T*_wn; _mP=p['R']*(_y[-1][3]-_y[-2][3])/_T*_In**2
    _tw=2*p['R']/(mu_n*p['r']**2); _tP=2*p['R']*p['tau']/(mu_n*p['r']**2)          # 答えの式 <ω>, R<I^2>
    assert _ok(_mw,_tw,1e-5) and _ok(_mP,_tP,1e-5)
