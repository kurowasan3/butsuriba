# 側壁の穴をふさぐ球：球面上の水のゲージ圧を数値積分して力を求め、縁の点の力（球面に垂直、λ≥0）を線形計画で
# 組み合わせてつり合いが取れるかを調べる（解説の閉曲面の議論・円錐の条件は使わない）
import numpy as np
from scipy.optimize import linprog, brentq
def water_force(R,a,d,rho,g,n=500):
    s=np.sqrt(R*R-a*a)
    # 球の中心を原点、x：水平（側壁から水の側へ）、z：鉛直上向き。側壁は x=-s。水に接するのは x>-s
    tc=np.arccos(-s/R)                       # 水に接するのは x>-s、すなわち θ<tc（θ は x 軸からの角）
    xt,wt=np.polynomial.legendre.leggauss(n//4); xp,wp=np.polynomial.legendre.leggauss(n//4)
    th=(xt+1)*tc/2; ph=(xp+1)*np.pi
    T,P=np.meshgrid(th,ph,indexing='ij'); W=np.outer(wt*tc/2,wp*np.pi)
    nx=np.cos(T); ny=np.sin(T)*np.cos(P); nz=np.sin(T)*np.sin(P)
    dA=R*R*np.sin(T)*W
    depth=d-R*nz; p=rho*g*depth
    F=-(p*dA)[...,None]*np.stack([nx,ny,nz],-1)
    Fs=F.reshape(-1,3).sum(0)
    tq=np.cross((R*np.stack([nx,ny,nz],-1)).reshape(-1,3),F.reshape(-1,3)).sum(0)
    return Fs,tq
def holds(R,a,d,rho,g,m,k=72):
    Fw,_=water_force(R,a,d,rho,g,200); s=np.sqrt(R*R-a*a)
    need=-(Fw+np.array([0,0,-m*g]))       # 縁が出すべき力
    ph=np.linspace(0,2*np.pi,k,endpoint=False)
    dirs=np.stack([np.full(k,s),-a*np.cos(ph),-a*np.sin(ph)])/R   # 縁の点 (-s, a cosφ, a sinφ) から O へ
    r=linprog(np.zeros(k),A_eq=dirs,b_eq=need,bounds=[(0,None)]*k,method='highs'); return r.status==0
R,a,rho,g=5.0,4.0,1.0,980.0
V=4/3*np.pi*R**3; c=R-np.sqrt(R*R-a*a); Vc=np.pi*c*c*(3*R-c)/3
Fw,tq=water_force(R,a,7.0,rho,g); print('F_water',Fw/g,'torque about O',tq/g)
assert np.allclose(tq,0,atol=1e-6*abs(Fw).max())
m=0.128*V
dmin=brentq(lambda d:1 if holds(R,a,d,rho,g,m) else -1,R,30,xtol=1e-6); print('d_min (k=72 rim points)',dmin)
lo=brentq(lambda x:1 if holds(R,a,R,rho,g,x*V) else -1,0.05,0.6,xtol=1e-6)
hi=brentq(lambda x:1 if holds(R,a,R,rho,g,x*V) else -1,0.6,3.0,xtol=1e-6); print('density range',lo,hi)
# 縁の点を有限個にした近似（多角形）なので、点を増やして極限に近づくことを確かめる
for k in [36,144]:
    print(k, brentq(lambda d:1 if holds(R,a,d,rho,g,m,k) else -1,R,30,xtol=1e-7))

dmin720=brentq(lambda d:1 if holds(R,a,d,rho,g,m,720) else -1,R,30,xtol=1e-10)
lo720=brentq(lambda x:1 if holds(R,a,R,rho,g,x*V,720) else -1,0.05,0.6,xtol=1e-10)
hi720=brentq(lambda x:1 if holds(R,a,R,rho,g,x*V,720) else -1,0.6,3.0,xtol=1e-10)
print('k=720',dmin720,lo720,hi720)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sets=[dict(R=5.0,a=4.0,d=7.0,ρ=1.0,g=9.8,m=0.128*V,V=V,V_c=Vc),dict(R=3.0,a=1.7,d=4.5,ρ=1.2,g=9.8,m=20.0)]
for s_ in sets[1:]:
    cc=s_['R']-np.sqrt(s_['R']**2-s_['a']**2); s_['V']=4/3*np.pi*s_['R']**3; s_['V_c']=np.pi*cc*cc*(3*s_['R']-cc)/3
def Fx(s_): return -water_force(s_['R'],s_['a'],s_['d'],s_['ρ'],s_['g'])[0][0]
def Fy(s_): return water_force(s_['R'],s_['a'],s_['d'],s_['ρ'],s_['g'])[0][2]
def dm(s_): return brentq(lambda d:1 if holds(s_['R'],s_['a'],d,s_['ρ'],s_['g'],s_['m'],720) else -1,1e-3,1e3,xtol=1e-9)
check(__file__,[('1','s',lambda s_:np.sqrt(s_['R']**2-s_['a']**2)),('1','c',lambda s_:s_['R']-np.sqrt(s_['R']**2-s_['a']**2)),
  ('2','F_x',Fx),('2','F_y',Fy),('3','d_min',dm),('4','d_min の値',lambda s_:dmin720),('5','下限',lambda s_:lo720),('5','上限',lambda s_:hi720)],vals=sets,tol=1e-6)
