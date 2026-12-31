# 回転台上の同軸円筒コンデンサー：電荷の運動による接線方向の力積を，いろいろな経路で数値的に足し合わせる
import numpy as np, sympy as sp
from scipy.integrate import quad
q,B,r1,r2,M,R,C,V,a,b,k,r,vr=sp.symbols('q B r_1 r_2 M R C V a b k r v_r',positive=True)
# (1) 力：q v × B（v=v_r r̂，B=B ẑ）。r̂=x̂ の点で
F=q*sp.Matrix([vr,0,0]).cross(sp.Matrix([0,0,B])); print('force',F.T)   # (0,-q v_r B,0)：-ŷ は r̂=x̂ の点で時計回り
assert F[1]==-q*vr*B
def du_path(qn,Bn,Mn,Rn,path,n=20001):
    """電荷 qn を経路 path(s)=(x,y), s∈[0,1] に沿って動かしたときの縁の速さの変化（反時計回り正）。
       各区間で力積 q dℓ×B を求め，その点の接線成分 × r / (M R) を足す"""
    s=np.linspace(0,1,n); P=np.array([path(x) for x in s]); dl=np.diff(P,axis=0); mid=(P[1:]+P[:-1])/2
    J=qn*np.cross(np.c_[dl,np.zeros(len(dl))],[0,0,Bn])[:,:2]          # 力積（電荷の速さによらず dℓ だけで決まる）
    torque=mid[:,0]*J[:,1]-mid[:,1]*J[:,0]                              # r×J の z 成分 ＝ r J_接線
    return torque.sum()/(Mn*Rn)
vals=[{q:0.7,B:1.3,r1:0.4,r2:1.1,M:2.0,R:1.5,C:0.3,V:2.2,a:0.25,b:0.9,k:0.6,r:0.7},{q:1.9,B:0.5,r1:0.9,r2:0.3,M:0.8,R:2.4,C:1.7,V:0.6,a:0.4,b:1.3,k:2.1,r:1.2}]
Res=[]
for s in vals:
    # (1) まっすぐ r1→r2（時計回りの変化を正にするため符号を反転）
    d1=-du_path(s[q],s[B],s[M],s[R],lambda x:((s[r1]+(s[r2]-s[r1])*x)*np.cos(0.3),(s[r1]+(s[r2]-s[r1])*x)*np.sin(0.3)))
    # (2) 正電荷 CV が a→b（半径方向）
    QQ=s[C]*s[V]; u1=-du_path(QQ,s[B],s[M],s[R],lambda x:((s[a]+(s[b]-s[a])*x),0.0))
    # (3) うず巻き状の導線で b→a（半径が行き来する経路）
    spiral=lambda x:((s[b]+(s[a]-s[b])*x+0.2*np.sin(9*np.pi*x))*np.cos(14*x),(s[b]+(s[a]-s[b])*x+0.2*np.sin(9*np.pi*x))*np.sin(14*x))
    u2=u1+(-du_path(QQ,s[B],s[M],s[R],spiral,200001))
    # (4) 誘導電場：半径 r の円で ∮E·dl = -dΦ/dt（反時計回り正，Φ は上向き）。B が毎秒 k 減る
    Eind=lambda rr: (np.pi*rr**2*s[k])/(2*np.pi*rr)
    T=s[B]/s[k]                                                          # 0 になるまでの時間
    dccw=(QQ*Eind(s[b])*T*s[b]+(-QQ)*Eind(s[a])*T*s[a])/(s[M]*s[R])      # 反時計回りの縁の速さの変化
    u3=u1-dccw
    # (5) L = M R u + B/2 (Q_P a^2 + Q_Q b^2) の各段階
    for L in [s[M]*s[R]*(-u1)+s[B]/2*(-QQ*s[a]**2+QQ*s[b]**2), s[M]*s[R]*(-u2), s[M]*s[R]*(-u3)]: assert abs(L)<1e-7, L
    Res.append(dict(d1=d1,u1=u1,u2=u2,E=Eind(s[r]),u3=u3,F=s[q]*0.8*s[B]))
    print({kk:round(float(x),9) for kk,x in Res[-1].items()})
at=lambda kk:(lambda s: Res[vals.index(s)][kk])
for s in vals: s[vr]=0.8
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1','力の大きさ',at('F')),('1','縁の速さの変化',at('d1')),('2','u_1',at('u1')),('3','u_2',at('u2')),('4','E',at('E')),('4','u_3',at('u3'))], vals=vals, tol=1e-6)
