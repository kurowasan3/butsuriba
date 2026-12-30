# PHY-GRV-023 検証：正三角形配置の3天体と，天体3が消えた後の2体運動
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
G,M,m,L=sp.symbols('G M m L',positive=True)
# 配置：天体1 (0, sqrt3 L/2)，天体2 (L/2,0)，天体3 (-L/2,0)
r1=sp.Matrix([0,sp.sqrt(3)*L/2]); r2=sp.Matrix([L/2,0]); r3=sp.Matrix([-L/2,0])
rG=(M*r1+m*r2+m*r3)/(M+2*m)
def F(ri,mi,rj,mj):
    d=rj-ri; return G*mi*mj*d/(d.norm()**3)
F1=F(r1,M,r2,m)+F(r1,M,r3,m)
F2=F(r2,m,r1,M)+F(r2,m,r3,m)
w2=G*(M+2*m)/L**3
# 各天体の合力 = m_i w^2 (rG - r_i) か
print('body1', sp.simplify(F1-M*w2*(rG-r1)))
print('body2', sp.simplify(F2-m*w2*(rG-r2)))
print('|F1|', sp.simplify(F1.norm()))
rho1=sp.simplify((r1-rG).norm()); rho2=sp.simplify((r2-rG).norm())
print('rho1',rho1,' rho2',sp.simplify(rho2-L*sp.sqrt(M**2+M*m+m**2)/(M+2*m)))
# 天体3消滅後：相対運動の遠点
v2=w2*L**2; mu=G*(M+m); r=sp.symbols('r',positive=True)
sol=sp.solve(sp.Eq((L**2*v2)/(2*r**2)-mu/r, v2/2-mu/L),r)
print('apsides',[sp.simplify(s) for s in sol])
a=(L+L*(M+2*m)/M)/2
thalf=sp.pi*sp.sqrt(a**3/(G*(M+m)))
print('t_half',sp.simplify(thalf-sp.pi*(M+m)/M*sp.sqrt(L**3/(G*M))))
# 数値：G=1,M=3,m=1,L=1
Gn,Mn,mn,Ln=1.0,3.0,1.0,1.0
w=np.sqrt(Gn*(Mn+2*mn)/Ln**3)
P=np.array([[0,np.sqrt(3)/2],[0.5,0],[-0.5,0]]); ms=np.array([Mn,mn,mn])
P=P-(ms[:,None]*P).sum(0)/ms.sum()
V=np.array([[-w*p[1],w*p[0]] for p in P])
def rhs(t,y,ms):
    n=len(ms); p=y[:2*n].reshape(n,2); v=y[2*n:].reshape(n,2); acc=np.zeros_like(p)
    for i in range(n):
        for j in range(n):
            if i!=j:
                d=p[j]-p[i]; acc[i]+=Gn*ms[j]*d/np.linalg.norm(d)**3
    return np.concatenate([v.ravel(),acc.ravel()])
T0=2*np.pi/w
s=solve_ivp(rhs,[0,T0],np.concatenate([P.ravel(),V.ravel()]),args=(ms,),rtol=1e-11,atol=1e-12)
pf=s.y[:6,-1].reshape(3,2)
print('rigid check (one period) side lengths',[np.linalg.norm(pf[i]-pf[j]) for i,j in[(0,1),(1,2),(0,2)]])
# 天体3を消す
y0=np.concatenate([P[:2].ravel(),V[:2].ravel()])
s2=solve_ivp(rhs,[0,10],y0,args=(ms[:2],),rtol=1e-11,atol=1e-12,dense_output=True,max_step=1e-3)
sep=np.linalg.norm(s2.y[0:2]-s2.y[2:4],axis=0)
k=np.argmax(sep[:len(sep)//1]); 
# 最初の極大
import scipy.signal as ss
pk=ss.argrelmax(sep)[0][0]
print('num max sep',sep[pk],' theory',Ln*(Mn+2*mn)/Mn)
print('num t',s2.t[pk],' theory',np.pi*(Mn+mn)/Mn*np.sqrt(Ln**3/(Gn*Mn)))

# 登録した答えとの照合（力を成分で足して ω を出し，天体3が消えた後は2天体の運動方程式を数値積分する）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_nm=np.linalg.norm; _cr=lambda p,q:p[0]*q[1]-p[1]*q[0]
def _run(G_,M_,m_,L_):
    ms_=np.array([M_,m_,m_]); p=L_*np.array([[0,np.sqrt(3)/2],[.5,0],[-.5,0]]); p=p-ms_@p/ms_.sum()          # 重心を原点に
    ac=lambda q,k:np.array([sum(G_*k[j]*(q[j]-q[i])/_nm(q[j]-q[i])**3 for j in range(len(k)) if j!=i) for i in range(len(k))])
    A=ac(p,ms_); w2_=[-(A[i]@p[i])/(p[i]@p[i]) for i in range(3)]
    assert max(abs(_cr(A[i],p[i])) for i in range(3))<1e-12*_nm(A[1])*L_ and np.ptp(w2_)<1e-12*w2_[0] and w2_[0]>0   # (1) 合力は重心向き，ω は共通
    w_=np.sqrt(w2_[0]); v=w_*np.c_[-p[:,1],p[:,0]]; k=ms_[:2]; d=p[1]-p[0]; u=v[1]-v[0]
    f=lambda t,y:np.r_[y[4:],ac(y[:4].reshape(2,2),k).ravel()]
    ev=lambda t,y:(y[2:4]-y[:2])@(y[6:]-y[4:6]); far=lambda t,y:ev(t,y); far.direction=-1; near=lambda t,y:ev(t,y); near.direction=1
    y_=np.r_[p[:2].ravel(),v[:2].ravel()]; end=1e-3/w_
    s0=solve_ivp(f,[0,end],y_,rtol=1e-11,atol=1e-13)                           # 始めの瞬間（距離の変化 0）を避けて出発
    far.terminal=2; s=solve_ivp(f,[end,1e5/w_],s0.y[:,-1],events=(far,near),method='DOP853',rtol=1e-11,atol=1e-13)
    sp_=_nm(s.y[2:4]-s.y[:2],axis=0); y1=s.y_events[0][0]; t_,t2_=s.t_events[0]
    E=lambda y:k@np.array([y[4:6]@y[4:6],y[6:]@y[6:]])/2-G_*M_*m_/_nm(y[2:4]-y[:2]); J=lambda y:M_*_cr(y[:2],y[4:6])+m_*_cr(y[2:4],y[6:])
    assert abs(E(s.y[:,-1])/E(y_)-1)<1e-7 and abs(J(s.y[:,-1])/J(y_)-1)<1e-7 and E(y_)-(M_*v[0]+m_*v[1])@(M_*v[0]+m_*v[1])/(2*(M_+m_))<0   # 保存則，束縛
    r1_=_nm(y1[2:4]-y1[:2]); assert sp_.min()>L_*(1-1e-7) and sp_.max()<r1_*(1+1e-7)      # 消滅の瞬間が最小，初めの極大が最大
    vc=k@v[:2]/k.sum(); q0=k@p[:2]/k.sum(); q1=k@y1[:4].reshape(2,2)/k.sum()              # 2天体の重心は −m v₃/(M+m) の等速直線運動
    assert _nm(vc+m_*v[2]/(M_+m_))<1e-12*_nm(v[1]) and _nm(q1-q0-vc*t_)<1e-6*L_ and abs((t2_-t_)/(2*t_)-1)<1e-5   # 距離の周期は 2t₁
    return dict(w=w_,r1=_nm(p[0]),r2=_nm(p[1]),v2=_nm(v[1]),u=_nm(u),th=np.degrees(np.arccos(u@d/_nm(u)/_nm(d))),Lm=r1_,t1=t_)
_sets=[dict(G=1.3,M=2.9,m=.71,L=.87),dict(G=.57,M=1.1,m=1.9,L=1.6)]; _res={s['M']:_run(s['G'],s['M'],s['m'],s['L']) for s in _sets}
_o=lambda n:(lambda s:_res[s['M']][n])
check(__file__, [('1','ω',_o('w')),('2','ρ_1',_o('r1')),('2','ρ_2',_o('r2')),('3','線分となす角',_o('th')),('4','L_max',_o('Lm')),('4','t_1',_o('t1'))], vals=_sets, tol=1e-6)
_tex=[]
for _s in _sets:
    _G,_M,_m,_L=[_s[k] for k in 'GMmL']; _r=_res[_M]
    _tex+=[('2 v_2',_r['v2'],np.sqrt(_G*(_M**2+_M*_m+_m**2)/((_M+2*_m)*_L))),('3 相対速度',_r['u'],np.sqrt(_G*(_M+2*_m)/_L))]
for _q in (.01,.3,8.):                                                          # m/M が小さくても大きくても同じ式（どの比でも束縛）
    _r=_run(1.,1.,_q,1.); _tex+=[('4 L_max',_r['Lm'],1+2*_q),('4 t_1',_r['t1'],np.pi*(1+_q))]
for _n,_p,_a in _tex: assert abs(_p-_a)<=1e-6*abs(_a),(_n,_p,_a)
assert max(abs(_nm(pf[i]-pf[j])-1) for i,j in ((0,1),(1,2),(0,2)))<1e-6 and abs(sep[pk]-5/3)<1e-5 and abs(s2.t[pk]/(4*np.pi/3/np.sqrt(3))-1)<1e-3   # 上の数値積分（M=3,m=1）
print('PHY-GRV-023：記述の式',len(_tex),'個と一致')
