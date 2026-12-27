# S0531-1: non-planar loop (cube hexagon) rotating in uniform field; vector area
import numpy as np, sympy as sp
a=1.0
P=np.array([[a,0,0],[a,a,0],[0,a,0],[0,a,a],[0,0,a],[a,0,a]])  # A B C D E F
def vec_area(P):
    S=np.zeros(3)
    for i in range(len(P)):
        S+=0.5*np.cross(P[i],P[(i+1)%len(P)])
    return S
print('vector area of A->B->C->D->E->F',vec_area(P))
# flux by direct surface integral: triangulate fan from centroid & integrate B.n numerically (B uniform -> same); use independent check via Stokes with vector potential A=(1/2)B x r
def flux_line(P,Bv,n=2000):
    tot=0
    for i in range(len(P)):
        p,q=P[i],P[(i+1)%len(P)]
        s=np.linspace(0,1,n+1); mid=(s[:-1]+s[1:])/2
        r=p+np.outer(mid,q-p); dr=(q-p)/n
        Avec=0.5*np.cross(Bv,r)
        tot+=np.sum(Avec@dr)
    return tot
B=1.0; w=1.0
def Rz(th): c,s=np.cos(th),np.sin(th); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
ts=np.linspace(0,2*np.pi,2001)
Phi=np.array([flux_line(P@Rz(t).T,np.array([B,0,0]),200) for t in ts])
print('Phi(0)=',Phi[0],' expect B a^2 =',B*a*a)
emf=-np.gradient(Phi,ts)
print('emf amplitude',emf.max(),' expect sqrt2 w B a^2',np.sqrt(2))
print('|emf| at t=0',abs(emf[0]),' expect wBa^2=1')
print('first t of max |emf|',ts[np.argmax(np.abs(emf[:600]))],' expect pi/4',np.pi/4)
print('Phi formula check',np.max(np.abs(Phi-np.sqrt(2)*B*a*a*np.cos(ts+np.pi/4))))
# inverse problem: random closed non-planar loop
rng=np.random.default_rng(1)
Q=rng.normal(size=(9,3))
S=vec_area(Q)
def amp(Q,axis):
    axis=axis/np.linalg.norm(axis)
    # field perpendicular to axis, rotating loop about axis
    e1=np.cross(axis,[0.3,0.7,0.1]); e1/=np.linalg.norm(e1)
    th=np.linspace(0,2*np.pi,721)
    ph=[]
    for t in th:
        c,s=np.cos(t),np.sin(t); K=np.array([[0,-axis[2],axis[1]],[axis[2],0,-axis[0]],[-axis[1],axis[0],0]])
        Rm=np.eye(3)+s*K+(1-c)*K@K
        ph.append(flux_line(Q@Rm.T,e1*B,40))
    ph=np.array(ph); return np.max(-np.gradient(ph,th))
V=[amp(Q,np.eye(3)[k]) for k in range(3)]
Vmax_formula=np.sqrt(sum(v*v for v in V)/2)
# brute-force max over axes
best=0
for k in range(300):
    ax=rng.normal(size=3); best=max(best,np.linalg.norm(S-np.dot(S,ax/np.linalg.norm(ax))*ax/np.linalg.norm(ax)))
print('V1..V3',V,' formula Vmax',Vmax_formula,' |S|wB',np.linalg.norm(S),' brute(axis sampling)',best)
print('direct amp for axis perp to S:',amp(Q,np.cross(S,[1,0,0])))
print('cube: Vx,Vy,Vz all sqrt2, Vmax sqrt3 ->',np.sqrt((2+2+2)/2))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_a,_B,_w,_t=sp.symbols('a B omega t',positive=True); _V=sp.symbols('V_1:4',positive=True)
_vals=[{_a:1.3,_B:.7,_w:1.9,_t:.23,_V[0]:1.3,_V[1]:1.7,_V[2]:1.9}, {_a:.6,_B:2.3,_w:.8,_t:1.7,_V[0]:2.6,_V[1]:1.1,_V[2]:2.2}]
_P=[sp.Matrix([int(_c) for _c in _q])*_a for _q in P]          # 頂点 A,B,C,D,E,F
_S=sum((_P[_i].cross(_P[(_i+1)%6]) for _i in range(6)),sp.zeros(3,1))/2     # 面積ベクトル
_Ph=_B*(sp.cos(_w*_t)*_S[0]-sp.sin(_w*_t)*_S[1])            # z 軸のまわりに ωt 回した面積ベクトルの x 成分 × B
_em=-sp.diff(_Ph,_t)
_tm=min((_c for _c in sp.solve(sp.diff(_em,_t),_t) if _c.subs(_w,1)>0),key=lambda _c: float(_c.subs(_w,1)))
# 軸 i のまわりの振幅は ωB×(軸に垂直な成分)。V1,V2,V3 から S の成分の2乗を解き、S に垂直な軸での振幅 ωB|S| を求める
_X=sp.symbols('X1:4'); _sq=sp.solve([sp.Eq(_V[_i]**2,(_w*_B)**2*(sum(_X)-_X[_i])) for _i in range(3)],_X,dict=True)[0]
_mx=sp.sqrt(sp.simplify((_w*_B)**2*sum(_sq[_c] for _c in _X)))
_VA=[_w*_B*sp.sqrt(_S.dot(_S)-_S[_i]**2) for _i in range(3)]
check(__file__, [('1','Φ(0)',_Ph.subs(_t,0)), ('2','Φ(t)',_Ph), ('2','V_0',sp.Abs(_em.subs(_t,_tm))), ('2','初めて最大になる時刻',_tm),
                 ('3','S の3成分',list(_S)), ('4','最大値',_mx), ('4','Aのコイルの値',_mx.subs(dict(zip(_V,_VA))))], vals=_vals)
# 線積分で求めた磁束（a=B=ω=1）と、でたらめな形のコイルの振幅
_n={_a:1,_B:1,_w:1}; _F=sp.lambdify(_t,_Ph.subs(_n))
assert np.max(np.abs(Phi-_F(ts)))<1e-9 and _ok(emf.max(),_em.subs(_t,_tm).subs(_n),1e-5) and abs(ts[np.argmax(np.abs(emf[:600]))]-float(_tm.subs(_n)))<2*(ts[1]-ts[0])
_m=float(_mx.subs(dict(zip(_V,map(float,V))))); assert _ok(amp(Q,np.cross(S,[1,0,0])),_m,1e-4) and best<=_m*(1+1e-4) and _ok(best,_m,1e-2)
