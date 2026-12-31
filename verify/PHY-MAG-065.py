# 抵抗力 -kv の電子模型：運動方程式を時間積分して定常状態を求め，ホール電場・導電率・コルビーノ円板の抵抗を出す
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq
m,e,n,k,E,B,j,mu,s0=sp.symbols('m e n k E B j mu sigma_0',positive=True)
def steady(mn,en,kn,Ev,Bz):
    f=lambda t,v:(-en*(np.array(Ev)+np.cross(v,[0,0,Bz]))-kn*np.array(v))/mn
    so=solve_ivp(f,[0,60*mn/kn],[0,0,0],rtol=1e-12,atol=1e-15); return so.y[:,-1]
vals=[{m:0.3,e:1.1,n:2.0,k:0.7,E:1.5,B:0.8,j:0.9},{m:1.2,e:0.6,n:0.5,k:1.9,E:0.4,B:2.7,j:1.6}]
R={}
for i,s in enumerate(vals):
    mn,en,nn,kn,En,Bn,jn=[s[x] for x in (m,e,n,k,E,B,j)]
    v=steady(mn,en,kn,[En,0,0],0); speed=np.linalg.norm(v); J1=-nn*en*v[0]; sig0=J1/En
    # (2) y 方向の速度が 0 で，x 方向の電流密度が j になる (E_x, E_y) を探す
    def resid(Ex,Ey): vv=steady(mn,en,kn,[Ex,Ey,0],Bn); return vv
    Ey=brentq(lambda Ey: resid(1.0,Ey)[1],-50,50,xtol=1e-14)   # E_x=1 のとき v_y=0 となる E_y（線形なので比で拡大）
    vv=resid(1.0,Ey); scale=jn/(-nn*en*vv[0]); EH=abs(Ey*scale); Ex=scale
    # (3) 電場が x 方向だけ
    v3=steady(mn,en,kn,[En,0,0],Bn); sig=-nn*en*v3[0]/En; tanp=abs(v3[1]/v3[0])
    # (4) 円板：各半径の導電率 sig（磁場あり）と sig0 で，∫dr/(2π r σ t) の比
    r1,r2=0.3,1.7; Rb=quad(lambda r:1/(2*np.pi*r*sig),r1,r2)[0]; R0=quad(lambda r:1/(2*np.pi*r*sig0),r1,r2)[0]
    R[i]=dict(speed=speed,j=J1,s0=sig0,EH=EH,Ex=Ex,sig=sig,tan=tanp,ratio=Rb/R0)
    print(R[i])
at=lambda key:(lambda s: R[[i for i in range(2) if vals[i] is s][0]][key])
vals2=[{**s,mu:s[e]/s[k],s0:s[n]*s[e]**2/s[k]} for s in vals]
at2=lambda key:(lambda s: R[[i for i in range(2) if vals2[i] is s][0]][key])
# (4)(5) の数値：比 1.25 から μB=0.5，B=0.50 T
mun=brentq(lambda x: 1+(x*0.50)**2-1.25,0,10); jr=mun*0.50
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__,[('1','速さ',at2('speed')),('1','j',at2('j')),('1','σ_0',at2('s0')),('2','E_H',at2('EH')),('2','E_x',at2('Ex')),('3','σ',at2('sig')),('3','tanφ',at2('tan')),
  ('4','R(B)/R(0)',at2('ratio')),('4','μ',mun),('5','j_θ/j_r',jr)],vals=vals2,tol=1e-6)
