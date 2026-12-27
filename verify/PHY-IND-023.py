# T20172-1: electromagnetic swing (rod in vertical B) with DC + resonant AC drive
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
M,l,g,B,L,R,E0,A,phi,eta,t,w=sp.symbols('M l g B L R E0 A phi eta t omega',positive=True)
th=sp.symbols('theta')
I0=E0/R
# equilibrium
print('eq tan phi:',sp.solve(sp.Eq(M*g*sp.sin(phi),B*I0*L*sp.cos(phi)),E0))
# linearized stiffness about phi with I=I0 (static part)
tau_=-M*g*l*sp.sin(th)+B*I0*L*l*sp.cos(th)
k_eff=-sp.diff(tau_,th).subs(th,phi)
k_eff=sp.simplify(k_eff.subs(E0,M*g*R*sp.tan(phi)/(B*L)))
print('stiffness',k_eff)
Om=sp.sqrt(k_eff/(M*l**2)); print('Omega',sp.simplify(Om))
# linear ODE: M l^2 eta'' + c eta' + K eta = (B L l cos phi) A sin(w t)/R
c=(B*L*l*sp.cos(phi))**2/R
beta=sp.simplify((B*L*l*sp.cos(phi)*A/R)/(c*Om)); print('beta at resonance',beta)
print('decay const (amplitude) 1/tau =',sp.simplify(c/(2*M*l**2)))
# numeric nonlinear check
vals=dict(M=0.2,l=0.5,g=9.8,B=0.5,L=0.4,R=2.0)
Mv,lv,gv,Bv,Lv,Rv=[vals[k] for k in ('M','l','g','B','L','R')]
def run(Rv,E0v,Av,T=None):
    ph=np.arctan(Bv*E0v*Lv/(Mv*gv*Rv)); Omv=np.sqrt(gv/(lv*np.cos(ph)))
    taud=2*Mv*Rv/(Bv*Lv*np.cos(ph))**2
    if T is None: T=25*taud
    def f(t,y):
        th,om=y; I=(E0v+Av*np.sin(Omv*t)-Bv*Lv*lv*om*np.cos(th))/Rv
        return [om,(-Mv*gv*lv*np.sin(th)+Bv*I*Lv*lv*np.cos(th))/(Mv*lv**2)]
    s=solve_ivp(f,[0,T],[ph,0],rtol=1e-10,atol=1e-12,dense_output=True,max_step=0.01)
    ts=np.linspace(T-10*2*np.pi/Omv,T,20000); Y=s.sol(ts)
    amp=(Y[0].max()-Y[0].min())/2
    I=(E0v+Av*np.sin(Omv*ts)-Bv*Lv*lv*Y[1]*np.cos(Y[0]))/Rv
    Pac=np.mean(Av*np.sin(Omv*ts)*I); Pj=np.mean(Rv*I**2)
    return ph,Omv,taud,amp,I.max()-I.min(),Pac,Pj
E0v=15.0; Av=0.01
for RR,EE in [(Rv,E0v),(2*Rv,2*E0v)]:
    ph,Omv,taud,amp,Ipp,Pac,Pj=run(RR,EE,Av)
    bth=Av/(Bv*Lv*lv*Omv*np.cos(ph))
    print(f'R={RR} E0={EE}: phi={ph:.5f} Omega={Omv:.5f} tau={taud:.3f} amp num={amp:.6f} th={bth:.6f}  I p-p={Ipp:.2e} (E0/R={EE/RR})  P_ac={Pac:.2e}  P_joule={Pj:.5f} vs E0^2/R={EE**2/RR:.5f}')

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_T,_p,_q,_r=sp.symbols('_T _p _q _r'); _ph=sp.Symbol('_ph'); _d=sp.Symbol('_d')
def _all(R_,E_,w_):
    """つり合い → φ のまわりの微小振動の式 → 定常状態。w_=None なら ω=Ω"""
    tan=sp.solve(sp.Eq(M*g*_T,B*(E_/R_)*L),_T)[0]; f=sp.atan(tan); h=B*L*l*sp.cos(f)       # h：電流 1 あたりのモーメント
    K=-sp.diff(-M*g*l*sp.sin(th)+B*(E_/R_)*L*l*sp.cos(th),th).subs(th,f); J=M*l**2
    O=sp.sqrt(K/J); dec=-sum(sp.roots(J*_r**2+(h**2/R_)*_r+K,_r,multiple=True))/2         # 減衰の速さ：特性方程式の解の実部
    W=O if w_ is None else w_
    y=_p*sp.cos(_d)+_q*sp.sin(_d); yd=W*y.diff(_d); ac=(A*sp.sin(_d)-h*yd)/R_              # _d=ωt、交流成分の電流
    e_=sp.expand(J*W*yd.diff(_d)+K*y-h*ac); so=sp.solve([e_.coeff(sp.cos(_d)),e_.coeff(sp.sin(_d))],[_p,_q],dict=True)[0]
    i=E_/R_+ac.subs(so); av=lambda z: sp.integrate(sp.expand(z),(_d,0,2*sp.pi))/(2*sp.pi)
    return dict(tan=tan,O=O,tau=1/dec,beta=sp.sqrt(so[_p]**2+so[_q]**2),i=i,Pac=av(A*sp.sin(_d)*i),Pj=av(R_*i**2))
_a=_all(R,E0,None); _b=_all(2*R,2*E0,_a['O'])
_vals=[{M:.23,l:.52,g:9.8,B:.57,L:.43,R:2.1,E0:14.3,A:.013,_d:.8}, {M:.37,l:.81,g:9.8,B:.91,L:.66,R:3.7,E0:9.7,A:.021,_d:2.9}]
for _s in _vals: _s[phi]=float(sp.atan(_a['tan']).subs(_s))
check(__file__, [('1','tanφ',_a['tan']), ('3','電流',_a['i']), ('4','交流電源の平均の仕事率',_a['Pac']), ('4','ジュール熱の時間平均',_a['Pj']),
                 ('5','τに相当する時間の倍率',_b['tau']/_a['tau'])], vals=_vals)
# 記述の欄 (2)(3)(5)
_Oa=sp.sqrt(g/(l*sp.cos(phi)))
_desc=[('Ω',_Oa,_a['O']), ('τ',2*M*R/(B*L*sp.cos(phi))**2,_a['tau']), ('β',A/(B*L*l*_Oa*sp.cos(phi)),_a['beta']),
       ('β の別の形',A/(B*L*sp.sqrt(g*l*sp.cos(phi))),_a['beta']), ("β'",A/(B*L*sp.sqrt(g*l*sp.cos(phi))),_b['beta'])]
for _nm,_ans,_got in _desc:
    for _s in _vals: assert _ok(sp.N(sp.sympify(_ans).subs(_s)),sp.N(sp.sympify(_got).subs(_s))), _nm
# 数値積分（近似なしの式、最後に計算した 2R・2E0 の場合）と比べる
_n={M:Mv,l:lv,g:gv,B:Bv,L:Lv,R:Rv,E0:E0v,A:Av}
assert _ok(amp,sp.N(_b['beta'].subs(_n)),1e-3) and Ipp<.05*Av/Rv and abs(Pac)<1e-4*Pj and _ok(Pj,sp.N(_b['Pj'].subs(_n)),1e-5)
