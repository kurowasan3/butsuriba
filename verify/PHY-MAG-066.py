# 同軸ケーブルの短絡板：内導体・外導体の電流（短絡板以外）の磁場をビオ・サバールの法則で数値計算し，板の電流にかかる力を積分する
import numpy as np, sympy as sp
from scipy.integrate import quad
mu0,I,a,b,r=sp.symbols('mu_0 I a b r',positive=True)
def B_cyl_end(rr,Rc,Itot,mu,Z=1e7):
    """半径 Rc の円筒面を z'∈[-Z,0] で +z 向きに流れる電流 Itot が，端の面 z=0 上の点 (rr,0,0) につくる磁場の y 成分（周方向）"""
    def dB(ph):
        x0,y0=Rc*np.cos(ph),Rc*np.sin(ph); dx,dy=rr-x0,-y0; rho=np.hypot(dx,dy)
        if rho<1e-12: return 0.0
        mag=mu*Itot/(2*np.pi)/(4*np.pi*rho)*(0-(-Z)/np.hypot(Z,rho))   # 有限の直線電流の式（sinθ2-sinθ1）
        # 向き：ẑ×(dx,dy)/rho の y 成分 = dx/rho
        return mag*dx/rho
    return quad(dB,0,2*np.pi,limit=400,points=[0,np.pi])[0]
vals=[{mu0:1.3,I:2.0,a:0.4,b:1.7,r:0.9},{mu0:0.7,I:3.1,a:0.2,b:0.9,r:0.35}]
R={}
for i,s in enumerate(vals):
    mn,In,an,bn=s[mu0],s[I],s[a],s[b]
    Bext=lambda rr: B_cyl_end(rr,an,In,mn)+B_cyl_end(rr,bn,-In,mn)   # 外導体は -z 向き
    K=lambda rr: In/(2*np.pi*rr)
    f_r=K(s[r])*Bext(s[r])
    F=quad(lambda rr: K(rr)*Bext(rr)*2*np.pi*rr,an,bn,limit=200)[0]
    # (4) 長さ l=1 の長方形の磁束（ケーブルの中の磁場は円を貫く電流から）と F=½L'I^2
    Bin=lambda rr: mn*In/(2*np.pi*rr); Lp=quad(Bin,an,bn)[0]/In
    assert abs(0.5*Lp*In**2/F-1)<1e-6
    R[i]=dict(f=f_r,F=F,Lp=Lp,Bin=Bin(s[r]))
    print(R[i])
at=lambda key:(lambda s: R[[i for i in range(2) if vals[i] is s][0]][key])
F5=1e-7*(1.0e5)**2*np.log(5)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__,[('1','a<r<bの磁束密度',at('Bin')),('1','r>bの磁束密度',0),('1','短絡板の外側の磁束密度',0),('2','K',I/(2*sp.pi*r)),('2','f',at('f')),('3','F',at('F')),('4',"L'",at('Lp'))],vals=vals,tol=1e-6,
      skip={('5','F'):'log 5 を 1.6 に丸めた値なので下で別に確かめる'})
assert abs(F5/1.6e3-1)<1.5e-2; print('(5) F =',F5,'≈ 1.6e3 N')
