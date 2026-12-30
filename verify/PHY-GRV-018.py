# Q110-1: spherical cavity -> uniform field; chord (Galileo) isochronism
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
rng=np.random.default_rng(0)
G=1.0; rho=1.0; R=1.0; d=0.45; b=0.4
w2=4*np.pi*G*rho/3
# (1) brute-force field at points in cavity by Monte Carlo over the solid (sphere minus cavity)
N=4_000_000
pts=rng.uniform(-R,R,(N,3)); pts=pts[(np.linalg.norm(pts,axis=1)<R)]
Op=np.array([d,0,0])            # cavity center on +x
pts=pts[np.linalg.norm(pts-Op,axis=1)>b]
dm=rho*(8*R**3)/N
for P in [Op, Op+np.array([0.2,0.1,-0.15]), Op+np.array([-0.3,0.,0.2])]:
    r=pts-P; E=G*dm*np.sum(r/np.linalg.norm(r,axis=1)[:,None]**3,axis=0)
    print('MC field',E,' theory',-w2*Op)
# (2) times along chords from P (cavity point farthest from O) to Q
gp=w2*d
P=Op+np.array([b,0,0])
def field(X): return -w2*X + w2*(X-Op)   # inside cavity
for phi in np.radians([0,20,45,70,85]):
    Q=Op+b*np.array([np.cos(np.pi-2*phi), np.sin(np.pi-2*phi),0])  # inscribed angle phi from diameter
    e=(Q-P)/np.linalg.norm(Q-P); Lc=np.linalg.norm(Q-P)
    def rhs(t,y): return [y[1], np.dot(field(P+y[0]*e),e)]
    ev=lambda t,y:y[0]-Lc; ev.terminal=True
    s=solve_ivp(rhs,[0,50],[0,0],events=ev,rtol=1e-11,atol=1e-12)
    print(f'phi={np.degrees(phi):.0f} angleQPO={np.degrees(np.arccos(-e[0])):.1f} T={s.t_events[0][0]:.6f} theory {2*np.sqrt(b/gp):.6f} vQ={s.y_events[0][0][1]:.5f} theory {gp*2*np.sqrt(b/gp)*np.cos(phi):.5f}')
# (4) b/R with b+d=R making T equal to quarter period of uniform sphere
bb=sp.symbols('b',positive=True); Rs=sp.symbols('R',positive=True)
sol=sp.solve(sp.Eq(4*bb/(Rs-bb),sp.pi**2/4),bb); print('b/R=',sp.simplify(sol[0]/Rs),float(sol[0].subs(Rs,1)))

# 登録した答えとの照合（重力は、点から見た各方向の物質の長さを足して求める。重ね合わせの結果 g'=(4/3)πGρd は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
_mu,_w=np.polynomial.legendre.leggauss(80); _az=np.arange(80)*2*np.pi/80
_N=np.array([[m,np.sqrt(1-m*m)*np.cos(a),np.sqrt(1-m*m)*np.sin(a)] for m in _mu for a in _az]); _W=np.repeat(_w,80)*2*np.pi/80   # 方向と立体角
_out=lambda X,C,s:(lambda q:-q+np.sqrt(q*q+s*s-(X-C)@(X-C)))(((X-C)*_N).sum(1))           # 球（中心 C、半径 s）の内の点 X から表面までの長さ
def _fld(X,G_,rho_,R_,d_=0,b_=0):              # 1/r² と体積 r²dr が打ち消すので、g=Gρ∮(物質の長さ)n dΩ
    L=_out(X,np.zeros(3),R_)-(_out(X,np.array([d_,0,0]),b_) if b_ else 0); return G_*rho_*((_W*L)[:,None]*_N).sum(0)
def _cav(s):                                   # 空洞内の色々な点の重力。どこでも同じで −x 向き（O′→O）
    F=np.array([_fld(np.array([s['d'],0,0])+s['b']*np.array(p),s['G'],s['rho'],s['R'],s['d'],s['b']) for p in ([0,0,0],[.5,.3,0],[-.6,.1,.2],[.1,-.4,.5],[0,.7,0])])
    assert np.ptp(F,axis=0).max()<1e-8*abs(F[0,0]) and F[0,0]<0 and np.abs(F[:,1:]).max()<1e-8*abs(F[0,0]); return F[0]
def _slide(s,phi):                             # P から角 φ の管の中の運動を積分。壁に着く時刻と速さ
    F=_cav(s); e=np.array([-np.cos(phi),np.sin(phi),0]); P_=np.array([s['b'],0,0])   # O′ を原点にとる
    ev=lambda t,y:np.linalg.norm(P_+y[0]*e)-s['b'] if y[0]>1e-6*s['b'] else -1.; ev.terminal=True; ev.direction=1
    q=solve_ivp(lambda t,y:[y[1],F@e],[0,99],[0,0],events=ev,rtol=1e-11,atol=1e-13,max_step=.05); return q.t_events[0][0],q.y_events[0][0][1]
def _fall(G_,rho_,R_=1.):                      # 空洞のない球を表面から中心まで（表面の近くは内側の点での比例を使う）
    k_=[-_fld(np.array([x*R_,0,0]),G_,rho_,R_)[0]/(x*R_) for x in (.2,.5,.7)]; assert np.ptp(k_)<1e-8*k_[0]   # 重力は中心からの距離に比例
    ev=lambda t,y:y[0]; ev.terminal=True; ev.direction=-1
    return solve_ivp(lambda t,y:[y[1],-k_[0]*y[0]],[0,99],[R_,0],events=ev,rtol=1e-12,atol=1e-14).t_events[0][0]
_sets=[dict(G=1.3,rho=.71,R=1.9,b=.67,d=.83,phi=.61),dict(G=.57,rho=2.3,R=1.2,b=.52,d=.68,phi=1.13)]                # 2組目は b+d=R
for _s in _sets: _t=[_slide(_s,p)[0] for p in (0,.3,.8,1.2,1.5)]; assert np.ptp(_t)<1e-7*_t[0]                    # T は φ によらない
_rat=lambda x:_slide(dict(G=1.,rho=1.,R=1.,b=x,d=1-x),.4)[0]/_fall(1.,1.)      # b+d=R のときの T/T0
_sc=[_rat(x) for x in np.linspace(.05,.95,19)]; assert np.all(np.diff(_sc)>0) and _sc[0]<1<_sc[-1]                  # 単調なので解は1つ
_bR=brentq(lambda x:_rat(x)-1,.2,.6,xtol=1e-10)
check(__file__, [('1',"g'",lambda s:-_cav(s)[0]),('2','T',lambda s:_slide(s,s['phi'])[0]),('3','T_0',lambda s:_fall(s['G'],s['rho'],s['R'])),('3','b/R',_bR)], vals=_sets)
_tex=[('2 V',_slide(s,s['phi'])[1],np.cos(s['phi'])*np.sqrt(16*np.pi*s['G']*s['rho']*s['b']*s['d']/3),1e-6) for s in _sets]+[('3 b/R の近似値',_bR,.38,.005/.38)]
for _n,_p,_a,_e in _tex: assert abs(_p-_a)<=_e*_a,(_n,_p,_a)
print('丸める前：b/R =',_bR,' b=d=R/2 のときの T/T0 =',_rat(.5),'（4/π =',4/np.pi,'）')
print('PHY-GRV-018：記述の式・数値',len(_tex),'個と一致')
