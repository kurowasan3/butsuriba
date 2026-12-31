# 直線電流のそばの長方形コイル：辺ごとの力をベクトルで計算（水平な辺も分割して計算），モーメントを数値で求め，運動方程式を数値積分して周期を測る
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
mu0,I1,I,h,b,d,J,ph=sp.symbols('mu_0 I_1 I h b d J phi',positive=True)
def Bwire(p,mu,i1):   # z 軸上の電流 i1（+z）の磁場
    x,y,z=p; r2=x*x+y*y; return mu*i1/(2*np.pi*r2)*np.array([-y,x,0.0])
def force_torque(s,phi,nseg=400):
    mu,i1,i,hh,bb,dd=[s[k] for k in (mu0,I1,I,h,b,d)]
    A=np.array([dd,0,0]); e=np.array([np.cos(phi),np.sin(phi),0])
    P=A+bb*e; Q=A-bb*e
    # 閉じた経路：P の下端→P の上端→Q の上端→Q の下端→P の下端（P は上向き電流）
    corners=[P+[0,0,-hh/2],P+[0,0,hh/2],Q+[0,0,hh/2],Q+[0,0,-hh/2],P+[0,0,-hh/2]]
    Ftot=np.zeros(3); Nz=0.0
    for c0,c1 in zip(corners[:-1],corners[1:]):
        ts=((np.arange(nseg)+0.5)/nseg)[:,None]; dl=(c1-c0)/nseg
        p=c0+(c1-c0)*ts; r2=p[:,0]**2+p[:,1]**2
        Bv=mu*i1/(2*np.pi*r2)[:,None]*np.c_[-p[:,1],p[:,0],0*r2]
        dF=i*np.cross(dl,Bv); Ftot+=dF.sum(0); rr=p-A; Nz+=(rr[:,0]*dF[:,1]-rr[:,1]*dF[:,0]).sum()
    return Ftot,Nz
vals=[{mu0:1.3,I1:2.0,I:0.7,h:3.0,b:0.6,d:1.5,J:0.4,ph:0.9},{mu0:0.8,I1:1.1,I:1.6,h:2.2,b:1.1,d:1.4,J:1.3,ph:2.5}]
R={}
for k,s in enumerate(vals):
    F0,_=force_torque(s,0.0); assert F0[0]>0   # 導線から遠ざかる向き（+x）
    _,Nphi=force_torque(s,s[ph])
    # 平衡点の安定性：π の両側でモーメントの符号が戻す向き，0 の両側で離す向き
    assert force_torque(s,np.pi+0.01)[1]<0<force_torque(s,np.pi-0.01)[1] and force_torque(s,0.01)[1]>0>force_torque(s,-0.01)[1]
    # 振幅の小さい振動を数値積分して周期を測る
    Nf=lambda q: force_torque(s,q,60)[1]
    psi0=1e-3
    Kest=-(Nf(np.pi+1e-4)-Nf(np.pi-1e-4))/2e-4; Test=2*np.pi*np.sqrt(s[J]/Kest)
    ev=lambda t,y:y[0]-np.pi; ev.direction=-1     # π を上から下へ横切る時刻
    so=solve_ivp(lambda t,y:[y[1],Nf(y[0])/s[J]],[0,2.6*Test],[np.pi+psi0,0],rtol=1e-11,atol=1e-15,events=ev)
    te=so.t_events[0]; Tn=te[1]-te[0]
    R[k]=dict(F=np.linalg.norm(F0),N=Nphi,T=Tn)
    print(R[k])
at=lambda key:(lambda s: R[[i for i in range(2) if vals[i] is s][0]][key])
S,B1=sp.symbols('S B_1',positive=True)
# (5) b→0 の極限：T を b について展開した主要項を，S=2bh，B1=μ0 I1/(2πd) で書き直したものと比べる
Texact=2*sp.pi*sp.sqrt(sp.pi*J*(d**2-b**2)**2/(mu0*I1*I*h*b*d*(d**2+b**2)))
lead=sp.limit(Texact*sp.sqrt(b),b,0)/sp.sqrt(b)
T5=lambda s: float(lead.subs(s))
v5=[{**s,S:2*s[b]*s[h],B1:s[mu0]*s[I1]/(2*np.pi*s[d])} for s in vals]
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
at5=lambda key:(lambda s: R[[i for i in range(2) if v5[i] is s][0]][key])
check(__file__,[('1','合力の大きさ',at5('F')),('2','N',at5('N')),('4','T',at5('T')),('5','T',lambda s: float(lead.subs({k_:s[k_] for k_ in (J,mu0,I1,I,h,b,d)})))],vals=v5,tol=1e-4)
# 数値積分の周期は振幅 1e-3 の非線形の分だけずれるので tol=1e-4
