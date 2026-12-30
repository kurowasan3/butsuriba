# K20046-1 verification: stiff elastic string = elastic circular wall; retracing projectile orbit
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
g,l,y0,u0,T=sp.symbols('g l y0 u0 T',real=True)
x1=u0*T; y1=y0-g*T**2/2; vx=u0; vy=-g*T
cond=sp.simplify(vy*x1-vx*y1)  # velocity parallel to OD
print('parallel condition:',sp.factor(cond),' -> T^2 =',sp.solve(cond,T**2) if False else sp.solve(sp.Eq(cond,0),T))
T2=-2*y0/g
eq=sp.Eq((u0**2*T2)+(y0-g*T2/2)**2,l**2)
print('u0^2 =',sp.solve(eq,u0**2))
u0sq=sp.solve(eq,u0**2)[0]
print('y0=-l/4: u0^2=',sp.simplify(u0sq.subs(y0,-l/4)),' D=',sp.simplify((sp.sqrt(u0sq*T2)).subs(y0,-l/4)),sp.simplify((y0-g*T2/2).subs(y0,-l/4)))
# numeric with finite k
gn,ln,mn=9.8,1.0,1.0
y0n=-ln/4; u0n=float(sp.sqrt(u0sq).subs({g:gn,l:ln,y0:y0n})); Tn=np.sqrt(-2*y0n/gn)
for kn in (1e5,1e7):
    def rhs(t,s):
        x,y,vx,vy=s; r=np.hypot(x,y); fx=fy=0.0
        if r>ln:
            f=-kn*(r-ln); fx=f*x/r; fy=f*y/r
        return [vx,vy,fx/mn,fy/mn-gn]
    sol=solve_ivp(rhs,[0,2*Tn+0.05],[0,y0n,u0n,0],rtol=1e-11,atol=1e-12,max_step=1e-4,dense_output=True)
    # time of return to x=0 after bounce
    ts=np.linspace(Tn,2*Tn+0.05,200001); xs=sol.sol(ts)[0]
    j=np.where((xs[:-1]>0)&(xs[1:]<=0))[0][0]; tr=ts[j]; st=sol.sol(tr)
    smax=max(np.hypot(*sol.sol(t)[:2])-ln for t in np.linspace(Tn-0.01,Tn+0.02,30001))
    print(f'k={kn:.0e}: return to x=0 at t={tr:.5f} (2T={2*Tn:.5f}) y={st[1]:.5f} (y0={y0n}) v=({st[2]:.4f},{st[3]:.4f}) vs (-{u0n:.4f},0); max stretch={smax:.5f} est sqrt(2glm/k)={np.sqrt(2*gn*ln*mn/kn):.5f}')
print('period 4T =',4*Tn,' = 2 sqrt(2l/g)=',2*np.sqrt(2*ln/gn))
# existence range: u0^2>0 requires l^2-4y0^2>0 with y0<0
print('range: ', sp.solve(sp.And(u0sq.subs({g:1,l:1})>0), y0) if False else 'u0^2 = g(l^2-4y0^2)/(-2y0) >0 -> -l/2<y0<0')

# 登録した答えとの照合（最初にひもを張る時刻を位置の式の根で求め、来た道を戻る u0 を走査で探す。答えの式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
def _fly(p,w,g_,l_):                           # 位置 p・速度 w から、次に円 r=l に着く (時刻, 位置, 速度)
    x_,y_=np.poly1d([w[0],p[0]]),np.poly1d([-g_/2,w[1],p[1]]); q_=x_*x_+y_*y_-l_*l_
    t_=min(r_.real for r_ in q_.roots if abs(r_.imag)<1e-9 and r_.real>1e-7)
    return t_,np.array([x_(t_),y_(t_)]),np.array([w[0],w[1]-g_*t_])
def _side(u_,y_,g_,l_):                        # D での速度の、OD に垂直な成分（u で割って符号を見やすくする）
    _,p,w=_fly((0,y_),(u_,0),g_,l_); return (p[0]*w[1]-p[1]*w[0])/u_/l_
def _us(y_,g_,l_,n_=241):                      # 来た道を戻る u0 を全部探す
    f=lambda q:_side(np.exp(q),y_,g_,l_); q_=np.log(np.sqrt(g_*l_))+np.linspace(np.log(.02),np.log(60),n_); v_=[f(q) for q in q_]
    return [np.exp(brentq(f,a,b,xtol=1e-14)) for a,b,c,d in zip(q_,q_[1:],v_,v_[1:]) if c*d<0]
def _one(s): r_=_us(s['y_0'],s['g'],s['l']); assert len(r_)==1; return r_[0]
_ys=np.arange(-.995,1,.01); _ok=np.array([len(_us(y_,1.,1.)) for y_ in _ys])     # (2)(3) y0 の範囲を総当たり
assert set(_ok)=={0,1} and np.all((_ok==1)==((_ys>-.5)&(_ys<0)))
def _refl(p,w): n_=p/np.hypot(*p); return w-2*w.dot(n_)*n_                       # OD 方向の成分だけ逆にする
def _cyc(g_,l_):                               # (4) 壁ではね返る運動を追い、(u0, D, 周期, D での速さ)
    y_=-l_/4; u_=_one(dict(y_0=y_,g=g_,l=l_)); t1,p1,w1=_fly((0,y_),(u_,0),g_,l_); w1r=_refl(p1,w1)
    assert np.allclose(w1r,-w1,atol=1e-8*u_)                                     # 直後の速度は直前のちょうど逆
    t2,p2,w2=_fly(p1,w1r,g_,l_); t3,p3,w3=_fly(p2,_refl(p2,w2),g_,l_)
    c_=p1+w1r*t1-np.array([0,g_*t1**2/2]); assert np.allclose(c_,[0,y_],atol=1e-8*l_) and np.allclose(w1r-[0,g_*t1],[-u_,0],atol=1e-8*u_)   # C に戻る
    assert np.allclose(p2,p1*[-1,1],atol=1e-7*l_) and np.allclose(p3,p1,atol=1e-7*l_) and np.allclose(w3,w1,atol=1e-7*u_)                # E、再び D
    return u_,p1[0],p1[1],t2+t3,np.hypot(*w1)
def _spring(s,grav=0):                         # (5) ひもが伸びている間の (最大の伸び, 時間)。D から運動方程式を数値積分
    m_,k_,g_,l_=(s[c] for c in 'mkgl'); u_,x_,y_,_,_=_cyc(g_,l_); _,p,w=_fly((0,-l_/4),(u_,0),g_,l_); tu=np.sqrt(m_/k_)
    def f(t,z): r_=np.hypot(z[0],z[1]); q_=-k_*(r_-l_)/m_/r_; return [z[2],z[3],q_*z[0],q_*z[1]-grav*g_]
    top=lambda t,z:z[0]*z[2]+z[1]*z[3]; top.direction=-1; back=lambda t,z:np.hypot(z[0],z[1])-l_; back.terminal=True; back.direction=-1
    o=solve_ivp(f,[0,20*tu],[*p,*w],method='DOP853',events=[top,back],rtol=1e-12,atol=1e-14,max_step=tu/5)
    return np.hypot(*o.y_events[0][0][:2])-l_,o.t_events[1][0]
_sets=[dict(g=9.7,l=1.3,y_0=-.41,m=.37,k=2.1e3),dict(g=2.9,l=.71,y_0=-.083,m=1.9,k=5.3e4)]
_c=lambda i:(lambda s:_cyc(s['g'],s['l'])[i])
check(__file__, [('2','T^2',lambda s:_fly((0,s['y_0']),(_one(s),0),s['g'],s['l'])[0]**2),('3','u_0^2',lambda s:_one(s)**2),
                 ('4','u_0',_c(0)),('4','D の x 座標',_c(1)),('4','D の y 座標',_c(2)),('4','周期',_c(3)),
                 ('5','s',lambda s:_spring(s)[0]),('5','Δt',lambda s:_spring(s)[1])], vals=_sets)
def _lim(a,b):                                 # y0 の端を細かく（a 側に解があり、b 側に無い）
    for _ in range(12): c_=(a+b)/2; a,b=(c_,b) if len(_us(c_,1.,1.,61)) else (a,c_)
    return a
_tex=[('3 y0/l の下限',_lim(-.45,-.6),-1/2,2e-3),('5 v_D^2/(g l)',_cyc(1.,1.)[4]**2,2,1e-6)]
for _n,_p,_a,_t in _tex: assert abs(_p-_a)<=_t*abs(_a),(_n,_p,_a)
_err=[]                                        # (5) k l/(m g) が大きいほど、重力を入れた伸び・時間が答えに近づき、s/l と Δt/T が 0 に近づく
for q_ in (1e2,1e4,1e6):
    s=dict(m=1.,g=1.,l=1.,k=q_); a_,b_=_spring(s),_spring(s,1); _err.append((abs(b_[0]/a_[0]-1),abs(b_[1]/a_[1]-1),a_[0],a_[1]*4/_cyc(1.,1.)[3]))
assert all(y_<x_/8 for A,B in zip(_err,_err[1:]) for x_,y_ in zip(A,B)) and max(_err[-1])<.005,_err
assert abs(smax/_spring(dict(m=mn,g=gn,l=ln,k=kn))[0]-1)<2e-3 and abs(tr/(2*Tn)-1)<2e-3                                # k=1e7 の全体の数値積分とも一致
print('近似のずれ（伸び，時間，s/l，Δt/T）=',[tuple(float('%.3g'%x) for x in e) for e in _err])
print('PHY-KIN-006：記述の数値',len(_tex),'個と一致')
