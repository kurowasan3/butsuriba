# 軸に吊った正方形の電流枠：辺を細かく分けて電流の力と重力の x 軸まわりのモーメントを足し，慣性モーメントも質量分布から計算し，運動方程式を数値積分して周期を測る
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar
m,g,a,I,B,th=sp.symbols('m g a I B theta',positive=True)
def pieces(an,thv,n=200):
    e=np.array([0,np.sin(thv),-np.cos(thv)]); X=np.array([1.0,0,0])
    P=np.zeros(3); Q=an*X; Rr=Q+an*e; S=P+an*e
    path=[Q,Rr,S,P]   # 電流 Q→R→S→P（RS では S→R が +x … ここでは R→S を -x とし，向きを合わせる）
    return P,Q,Rr,S,e
def torque(s,thv,Bvec,n=400):
    mn,gn,an,In=s[m],s[g],s[a],s[I]
    P,Q,Rr,S,e=pieces(an,thv)
    loop=[P,S,Rr,Q,P]   # RS で S→R が +x 向きになる回り方：P→S→R→Q→P
    Nx=0.0
    for c0,c1 in zip(loop[:-1],loop[1:]):
        ts=((np.arange(n)+0.5)/n)[:,None]; p=c0+(c1-c0)*ts; dl=(c1-c0)/n
        dF=np.broadcast_to(In*np.cross(dl,Bvec)+np.array([0,0,-mn*gn/4/n]),p.shape)   # 各辺の質量 m/4
        Nx+=(p[:,1]*dF[:,2]-p[:,2]*dF[:,1]).sum()
    return Nx
def inertia(s,n=4000):
    an,mn=s[a],s[m]; P,Q,Rr,S,e=pieces(an,0.0); Jx=0
    for c0,c1 in [(P,Q),(Q,Rr),(Rr,S),(S,P)]:
        ts=((np.arange(n)+0.5)/n)[:,None]; p=c0+(c1-c0)*ts; Jx+=(mn/4/n*(p[:,1]**2+p[:,2]**2)).sum()
    return Jx
def period(s,Bvec,th0):
    Jn=inertia(s); N=lambda q: torque(s,q,Bvec,80)
    K=-(N(th0+1e-5)-N(th0-1e-5))/2e-5; assert K>0
    Test=2*np.pi*np.sqrt(Jn/K); ev=lambda t,y:y[0]-th0; ev.direction=-1
    so=solve_ivp(lambda t,y:[y[1],N(y[0])/Jn],[0,2.6*Test],[th0+1e-4,0],rtol=1e-11,atol=1e-15,events=ev)
    te=so.t_events[0]; return te[1]-te[0]
vals=[{m:0.5,g:9.8,a:0.4,I:3.0,B:1.2,th:0.7},{m:0.9,g:9.8,a:0.3,I:20.0,B:1.5,th:2.0}]   # 1組目は I<I0，2組目は I>I0
R={}
for k,s in enumerate(vals):
    Jn=inertia(s); assert abs(Jn/(5/12*s[m]*s[a]**2)-1)<1e-6
    Nth=torque(s,s[th],np.array([0,s[B],0]))
    I0=s[m]*s[g]/(2*s[a]*s[B])   # 下でモーメントの符号が変わる電流として確かめる
    s2=dict(s); f=lambda i: (s2.__setitem__(I,i), torque(s2,0.01,np.array([0,s[B],0])))[1]
    I0n=brentq(f,1e-6,100*I0,xtol=1e-14)
    stab=0.0 if s[I]<I0n else np.pi
    Tn=period(s,np.array([0,s[B],0]),stab)
    # (4) 磁場を +z：つり合いの角と周期
    Bz=np.array([0,0,s[B]]); the=brentq(lambda q: torque(s,q,Bz),-np.pi/2+1e-9,0,xtol=1e-14)
    T4=period(s,Bz,the)
    # (5) 磁場の向きを yz 面内で回したときの周期の最小
    def Tdir(ang):
        Bv=s[B]*np.array([0,np.cos(ang),np.sin(ang)])
        # 安定なつり合いを探す
        qs=np.linspace(-np.pi,np.pi,721); Ns=[torque(s,q,Bv,40) for q in qs]
        i=[j for j in range(720) if Ns[j]>0>=Ns[j+1]][0]; q0=brentq(lambda q:torque(s,q,Bv,80),qs[i],qs[i+1])
        Jn_=Jn; K=-(torque(s,q0+1e-5,Bv)-torque(s,q0-1e-5,Bv))/2e-5; return 2*np.pi*np.sqrt(Jn_/K)
    res=minimize_scalar(Tdir,bounds=(np.pi/2,3*np.pi/2),method='bounded',options={'xatol':1e-9})
    assert abs(res.x-np.pi)<1e-4    # B が -y 向き
    R[k]=dict(N=Nth,I0=I0n,T=Tn,tana=-np.tan(the),T4=T4,Tmin=res.fun)
    print(k,R[k])
at=lambda key:(lambda s: R[[i for i in range(2) if vals[i] is s][0]][key])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
# (2) の T は I<I0 の組（1組目），(3) の T' は I>I0 の組（2組目）でしか根号の中が正にならないので，組ごとに分けて照合する
common=[('1','N',at('N')),('2','I_0',at('I0')),('4','tanα',at('tana')),('4',"T''",at('T4')),('5','T_min',at('Tmin'))]
check(__file__,common+[('2','T',at('T'))],vals=[vals[0]],tol=1e-5,skip={('3',"T'"):'I<I0 の組では根号の中が負．2組目で照合する'})
check(__file__,common+[('3',"T'",at('T'))],vals=[vals[1]],tol=1e-5,skip={('2','T'):'I>I0 の組では根号の中が負．1組目で照合する'})
