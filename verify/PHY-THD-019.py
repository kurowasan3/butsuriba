# 改題（2026-12-30）：加速する列車内の空気の圧力分布と、前に傾く風船
import sympy as sp, numpy as np
p,m,R,T,a,L,g,M,V,rho=sp.symbols('p m R T a L g M V rho',positive=True)
rho_v=1.0e5*2.9e-2/(8.3*290); print('rho=',rho_v)
dp_v=round(rho_v,1)*2.0*5.0; print('dp=',dp_v, ' (rho 未丸め：',rho_v*10,')')
# 圧力の場 p(x,z)=p0-ρ a x-ρ g z を球面で数値積分して浮力を求め、風船のつり合いから角と張力を出す
def balloon(rhov,av,gv,Mv,Vv):
    rr=(3*Vv/(4*np.pi))**(1/3); n=400
    th=(np.arange(n)+0.5)*np.pi/n; ph=(np.arange(2*n)+0.5)*np.pi/n
    TH,PH=np.meshgrid(th,ph); nx=np.sin(TH)*np.cos(PH); ny=np.sin(TH)*np.sin(PH); nz=np.cos(TH)
    dA=rr**2*np.sin(TH)*(np.pi/n)**2
    pr=1e5-rhov*av*rr*nx-rhov*gv*rr*nz
    Fx=-(pr*nx*dA).sum(); Fz=-(pr*nz*dA).sum()
    Fx+=-Mv*av; Fz+=-Mv*gv          # 慣性力（後ろ向き）と重力
    return Fx/Fz, np.hypot(Fx,Fz)    # 張力は残りの合力とつり合う（糸は合力の向き）
for (rv,av,gv,Mv,Vv) in ((1.2,2.0,9.8,0.004,0.01),(1.3,3.1,9.8,0.001,0.004)):
    tn,S=balloon(rv,av,gv,Mv,Vv)
    assert abs(tn-av/gv)<1e-4 and abs(S-(rv*Vv-Mv)*np.hypot(av,gv))<1e-4*S, (tn,S)
# 等圧面の傾き：p=一定 → ρ a dx + ρ g dz = 0
x,z=sp.symbols('x z'); pf=-rho*a*x-rho*g*z
assert sp.simplify(-sp.diff(pf,x)/sp.diff(pf,z)+a/g)==0   # dz/dx=-a/g（前ほど低い）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{p:1.0e5,m:0.029,R:8.3,T:290,a:2.0,L:5.0,g:9.8,M:0.004,V:0.01,rho:1.2},{p:0.7,m:1.3,R:2.1,T:0.6,a:3.1,L:0.8,g:9.8,M:0.001,V:0.004,rho:1.3}]
check(__file__,[('1','ρ',p*m/(R*T)),('1','ρの値',round(rho_v,1)),('2','Δp',rho*a*L),('2','Δpの値',dp_v),('2','tanφ',a/g),
 ('3','tanθ',lambda v:balloon(v[rho],v[a],v[g],v[M],v[V])[0]),('3','張力',lambda v:balloon(v[rho],v[a],v[g],v[M],v[V])[1])],vals=vals,tol=1e-3)
