# M44-1: circular orbit r0=3R; probe (m1) ejected radially outward; shuttle (m-m1) gets inward radial speed v0/2.
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
G,M,R,m,m1,r=sp.symbols('G M R m m1 r',positive=True)
r0=3*R; v0=sp.sqrt(G*M/r0); T0=2*sp.pi*r0/v0
print('(1) v0',v0,' T0',sp.simplify(T0))
w2=v0/2
h=r0*v0  # tangential component unchanged
E=sp.Rational(1,2)*(v0**2+w2**2)-G*M/r0
rs=sp.solve(sp.Eq(h**2/(2*r**2)-G*M/r,E),r); print('(2) apsides',rs)
vp=h/min(rs,key=lambda e: e.subs(R,1)); print('    v_perigee',sp.simplify(vp))
a=sum(rs)/2; print('(3) T/T0=',sp.simplify((a/r0)**sp.Rational(3,2)))
w1=(m-m1)*w2/m1
cond=sp.solve(sp.Eq(v0**2+w1**2,2*G*M/r0),m1); print('(4) boundary m1=',cond)
vinf=sp.sqrt(v0**2+w1**2-2*G*M/r0).subs(m1,m/4); print('(5) vinf',sp.simplify(vinf))
# numeric orbit (GM=1,R=1)
def f(t,y):
    x,yy,vx,vy=y; rr=np.hypot(x,yy); return [vx,vy,-x/rr**3,-yy/rr**3]
r0n=3.0; v0n=np.sqrt(1/r0n)
sol=solve_ivp(f,[0,200],[r0n,0,-v0n/2,v0n],rtol=1e-12,atol=1e-12,max_step=0.01)
rr=np.hypot(sol.y[0],sol.y[1]); print('num rmin,rmax',rr.min(),rr.max())
# period: angle wraps
ang=np.unwrap(np.arctan2(sol.y[1],sol.y[0])); idx=np.searchsorted(ang,2*np.pi)
T0n=2*np.pi*r0n/v0n
print('num T/T0', sol.t[idx]/T0n, ' th', float((sp.Rational(4,3))**sp.Rational(3,2)))

# 登録した答えとの照合（力積をベクトルで解き、軌道は運動方程式の数値積分で求める）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.integrate import quad
from scipy.optimize import brentq
def _orb(GM_,r_,vr,vt,tmax):                   # P=(0,r) から。動径方向 vr（外向き正）、垂直方向 vt（左向き）
    F=lambda t,y:[y[2],y[3],*(-GM_*y[:2]/np.hypot(y[0],y[1])**3)]
    aps=lambda t,y:y[0]*y[2]+y[1]*y[3]         # 動径と速度が垂直になる点
    rev=lambda t,y:y[0] if y[1]>0 else 1.      # 1周して P の方向に戻る（右側から x=0 を横切る）
    rev.direction=-1
    return solve_ivp(F,[0,tmax],[0,r_,-vt,vr],method='DOP853',rtol=1e-12,atol=1e-13,events=[aps,rev])
def _calc(s):
    GM_,R_,m_,m1_=s['G']*s['M'],s['R'],s['m'],s['m1']; r_=3*R_
    v=brentq(lambda v:m_*v*v/r_-GM_*m_/r_**2,1e-6,1e3,xtol=1e-15)               # 円運動の運動方程式
    P=lambda o:[t for t in o.t_events[1] if t>1e-3*r_/v][0]                     # 1周の時間
    To=P(_orb(GM_,r_,0,v,8*r_/v))
    J=(m_-m1_)*v/2                                                             # ばねの力積（OP方向）。本体の OP 成分が −v0/2 になる大きさ
    b=np.array([0.,v])+np.array([-J,0.])/(m_-m1_); p=lambda x:np.array([(1-x)*v/2/x,v])   # 本体と探査機の（OP成分、垂直成分）。x=m1/m
    assert np.allclose((m_-m1_)*b+m1_*p(m1_/m_),[0,m_*v])                       # 2成分とも運動量が保存
    o=_orb(GM_,r_,*b,12*r_/v); q=np.array(o.y_events[0]); d=np.hypot(q[:,0],q[:,1]); sp_=np.hypot(q[:,2],q[:,3])
    assert d.min()>R_ and P(o)>0                                               # 地表にぶつからずに1周する
    En=lambda x:p(x)@p(x)/2-quad(lambda z:GM_/z**2,r_,np.inf)[0]               # 探査機のエネルギー（引力の仕事を積分）
    xs=np.linspace(.01,.99,981); e=np.array([En(x) for x in xs[::20]]); xb=brentq(En,.05,.95,xtol=1e-14)
    assert all((e>=0)==(xs[::20]<=xb))                                         # 脱出するのは境目より小さい側だけ
    z=np.geomspace(1,1e9,400)*r_; assert all(2*GM_/z-(r_*v/z)**2>0)             # 境目（E=0）でも外向きの速さは 0 にならない：等号を含む
    esc=[len(_orb(GM_,r_,*p(x),300*r_/v).t_events[0]) for x in (.30,.32,.36,.5)]; assert esc[:2]==[0,0] and min(esc[2:])>0   # 積分でも戻る・戻らないが分かれる
    return dict(v0=v,T0=To,rmin=d.min(),rmax=d.max(),perp=b[1],vp=sp_[d.argmin()],T=P(o),w=p(m1_/m_)[0],xb=xb,vinf=np.sqrt(2*En(.25)))
_sets=[dict(G=1.3,M=2.7,R=.83,m=1.9,m1=.37),dict(G=.61,M=1.7,R=1.46,m=3.1,m1=1.3)]
_res=[_calc(s) for s in _sets]
for s,q in zip(_sets,_res): s.update(v_0=q['v0'],T_0=q['T0'])
_f=lambda k:(lambda s:_res[[a['G'] for a in _sets].index(s['G'])][k])
check(__file__, [('1','v_0',_f('v0')),('2','r_min',_f('rmin')),('2','r_max',_f('rmax')),('3','T',_f('T')),('4','w',_f('w')),('5','速さ',_f('vinf'))], vals=_sets, tol=1e-7)
for s,q in zip(_sets,_res):
    _GM,_R,_v=s['G']*s['M'],s['R'],q['v0']
    _tex=[('1 T0',q['T0'],6*np.pi*_R*np.sqrt(3*_R/_GM)),('2 垂直成分',q['perp'],_v),('3 v_p',q['vp'],np.sqrt(3)/2*np.sqrt(_GM/_R)),('4 境目 m1/m',q['xb'],1/3)]
    for n,a,b in _tex: assert abs(a-b)<=1e-7*abs(b),(n,a,b)
print('PHY-GRV-001：記述の式',len(_tex),'個と一致  T/T0 =',_res[0]['T']/_res[0]['T0'],' v∞/v0 =',_res[0]['vinf']/_res[0]['v0'])
