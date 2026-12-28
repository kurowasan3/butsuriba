# P57-1 トムソン模型：一様帯電球内の2電子・3電子
import sympy as sp, numpy as np, math
from scipy.integrate import solve_ivp
k,e,R,m,a,r,s=sp.symbols('k e R m a r s',positive=True)
# (1) ガウス: E*4πr^2 = 4πk * 2e r^3/R^3
E=sp.solve(sp.Eq(sp.Symbol('E')*4*sp.pi*r**2,4*sp.pi*k*2*e*r**3/R**3),sp.Symbol('E'))[0]
print('(1)E=',E)
# (2) 2電子のつり合い
a2=sp.solve(sp.Eq(e*E.subs(r,a),k*e**2/(2*a)**2),a)
print('(2) a=',a2)
# (3) x軸上の力：電子1(位置x1),電子2(位置x2) ; F1 = -2ke^2 x1/R^3 + ke^2/(x1-x2)^2 (x1>x2)
x1,x2=sp.symbols('x1 x2',real=True)
F1=-2*k*e**2*x1/R**3+k*e**2/(x1-x2)**2
F2=-2*k*e**2*x2/R**3-k*e**2/(x1-x2)**2
J=sp.Matrix([[sp.diff(F1,x1),sp.diff(F1,x2)],[sp.diff(F2,x1),sp.diff(F2,x2)]]).subs({x1:R/2,x2:-R/2})
ev=(-J/m).eigenvals()
print('(3) omega^2:',[sp.simplify(v) for v in ev])
# 数値：呼吸モードの周期
kk,ee,RR,mm=1,1,1,1
def f(t,y):
    X1,X2,V1,V2=y
    f1=-2*X1+1/(X1-X2)**2; f2=-2*X2-1/(X1-X2)**2
    return [V1,V2,f1,f2]
eps=1e-3
so=solve_ivp(f,[0,20],[0.5+eps,-0.5-eps,0,0],rtol=1e-12,atol=1e-14,dense_output=True)
t=np.linspace(0,20,200001); X=so.sol(t)[0]-0.5
zc=t[1:][(X[:-1]>0)&(X[1:]<=0)]
print('breathing period numeric',zc[1]-zc[0],' theory',2*math.pi/math.sqrt(6))
so=solve_ivp(f,[0,20],[0.5+eps,-0.5+eps,0,0],rtol=1e-12,atol=1e-14,dense_output=True)
X=so.sol(t)[0]-0.5; zc=t[1:][(X[:-1]>0)&(X[1:]<=0)]
print('COM period numeric',zc[1]-zc[0],' theory',2*math.pi/math.sqrt(2))
# (4) 3電子 (球の電荷3e) 正三角形
E3=k*3*e*a/R**3
rep=2*k*e**2/(3*a**2)*sp.cos(sp.pi/6)
a3=sp.solve(sp.Eq(e*E3,rep),a)
print('(4) a=',a3,' side=',[sp.simplify(sp.sqrt(3)*x) for x in a3])
# 数値で3電子の平衡を緩和法で確認
def force(P):
    F=-3*P.copy()
    for i in range(3):
        for j in range(3):
            if i!=j:
                d=P[i]-P[j]; F[i]+=d/np.linalg.norm(d)**3
    return F
P=np.array([[0.3,0,0.01],[-0.2,0.4,0],[-0.1,-0.3,-0.02]])
for _ in range(20000): P+=0.01*force(P)
print('numeric distances',[np.linalg.norm(P[i]-P[j]) for i,j in [(0,1),(1,2),(0,2)]],' from center',np.linalg.norm(P,axis=1))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{k:1.3,e:.7,R:.6,m:.38,r:.23}, {k:.8,e:2.1,R:1.7,m:2.3,r:1.1}]
from scipy.integrate import quad
from scipy.optimize import brentq
def _field(v,Z,x):                       # 電荷 Ze の球を薄い球殻に分け、中心から x の点の電場を足す（球殻の輪の和）
    u,w=np.polynomial.legendre.leggauss(60); rho=Z*v[e]/(4*np.pi*v[R]**3/3)
    ring=lambda s_: np.sum(w*(x-s_*u)/(x*x+s_*s_-2*x*s_*u)**1.5)/2*4*np.pi*s_**2*rho*v[k]
    assert abs(ring(1.6*x))<1e-9*ring(.5*x)                             # 外側の球殻は内部に電場をつくらない
    g,h=np.polynomial.legendre.leggauss(40); c=.5*x; return float(sum(h_*c/2*ring(c/2*(1+g_)) for g_,h_ in zip(g,h)))+_mid(v,ring,x)
def _mid(v,ring,x):                      # x に近い球殻（.5x〜x）は、中心の点電荷と同じ電場をつくることを使う
    rho_=(x**3-(.5*x)**3); return ring(.25*x)/(4*np.pi*(.25*x)**2)*(4*np.pi/3)*rho_
_K=lambda v,Z: v[e]*_field(v,Z,.4*v[R])/(.4*v[R])                      # 電子を O に引くばね定数
def _force(P,v,Z):
    F=np.array([-_K0*p if np.linalg.norm(p)<=v[R] else -Z*v[k]*v[e]**2*p/np.linalg.norm(p)**3 for p in P])
    for i in range(len(P)):
        for j in range(len(P)):
            if i!=j: d=P[i]-P[j]; F[i]+=v[k]*v[e]**2*d/np.linalg.norm(d)**3
    return F
def _relax(v,N):                         # 立体の中の適当な位置から始め、力の向きに少しずつ動かしてつり合いを探す
    global _K0; _K0=_K(v,N); g_=np.random.default_rng(N+int(100*v[R])); out=[]
    for _ in range(3):
        P=g_.normal(size=(N,3))*.3*v[R]
        for _ in range(1500): P=P+.1/_K0*_force(P,v,N)
        out.append(P)
    return out
def _hess(P,v,N):
    global _K0; _K0=_K(v,N); n_=3*N; H=np.zeros((n_,n_)); h=1e-5*v[R]
    for i in range(n_):
        d=np.zeros(n_); d[i]=h; H[:,i]=-(_force(P+d.reshape(N,3),v,N)-_force(P-d.reshape(N,3),v,N)).ravel()/(2*h)
    return np.sort(np.linalg.eigvalsh((H+H.T)/2))/_K0
def _omega(v,sg,amp):                    # 1次元の運動方程式を積分し、つり合いを横切る時刻から角振動数を出す
    K_=_K(v,2); c=v[k]*v[e]**2; a0=brentq(lambda x:K_*x-c/(4*x*x),1e-3*v[R],v[R],xtol=1e-15); u=amp*v[R]
    pull=lambda x: -K_*x if abs(x)<=v[R] else -2*c*x/abs(x)**3
    f=lambda t,y:[y[2],y[3],(pull(y[0])+c/(y[0]-y[1])**2)/v[m],(pull(y[1])-c/(y[0]-y[1])**2)/v[m]]
    g=lambda t,y:y[0]-a0; g.direction=-1
    T=2*np.pi*np.sqrt(v[m]/K_); s_=solve_ivp(f,[0,3.2*T],[a0+u,-a0+sg*u,0,0],events=g,rtol=1e-10,atol=1e-13)
    return 2*np.pi/(s_.t_events[0][1]-s_.t_events[0][0])
_P2={id(_v):_relax(_v,2) for _v in _vals}; _P3={id(_v):_relax(_v,3) for _v in _vals}
_key=lambda v:[id(_v) for _v in _vals if abs(_v[R]-v[R])<1e-12][0]
check(__file__, [('1','E(r)',lambda v:_field(v,2,v[r])), ('2','a',lambda v:np.linalg.norm(_P2[_key(v)][0][0])), ('3','ω_1',lambda v:_omega(v,1,.01)),
                 ('4','s',lambda v:np.linalg.norm(_P3[_key(v)][0][0]-_P3[_key(v)][0][1]))], vals=_vals)
_tex=[('3 ω2',lambda v:_omega(v,-1,1e-4),sp.sqrt(6*k*e**2/(m*R**3))), ('3 ω2/ω1',lambda v:_omega(v,-1,1e-4)/_omega(v,1,1e-4),sp.sqrt(3))]
for _n,_a,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _v in _vals: assert _ok(_f.subs(_v),_a(_v),1e-5), _n
for _v in _vals:
    for P_ in _P2[id(_v)]: assert np.allclose(P_[0],-P_[1],atol=1e-7) and _ok(np.linalg.norm(P_[0]),_v[R]/2)   # どこから始めても O について対称
    for P_ in _P3[id(_v)]:
        assert all(_ok(np.linalg.norm(P_[i]-P_[j]),_v[R]) for i,j in ((0,1),(1,2),(0,2))) and np.linalg.norm(P_.sum(0))<1e-6
    _h2,_h3=_hess(_P2[id(_v)][0],_v,2),_hess(_P3[id(_v)][0],_v,3)
    assert np.all(np.abs(_h2[:2])<1e-4) and _h2[2]>.5 and np.all(np.abs(_h3[:3])<1e-4) and _h3[3]>.5             # 回転（向きを変えるだけ）は中立、ほかの向きは安定
    assert _ok(_omega(_v,1,.49),_omega(_v,1,.01),1e-6)            # (i) 振幅 0.49R でも同じ
    assert _omega(_v,1,.7)<.99*_omega(_v,1,.01)                   # 注意：振幅が R/2 を超えて球の外に出ると単振動でない
    assert abs(_omega(_v,-1,.2)/_omega(_v,-1,1e-4)-1)>1e-2        # (ii) は振幅が大きいと角振動数が変わる
