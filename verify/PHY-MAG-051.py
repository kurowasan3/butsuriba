# 回転する帯電円筒：電流→磁場，電子軌道の数値積分，誘導電場，余分な力のモーメントの仕事を時間積分し磁場のエネルギーと比べる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq
mu0,lam,w,m,e,a,beta,r,t=sp.symbols('mu_0 lambda omega m e a beta r t',positive=True)
# (1) 電荷が1周する時間 2π/ω の間に，ある断面を長さ1あたり λ の電荷が通る
K=lam/(2*sp.pi/w); B=mu0*K
# (3) 半径 r の円の磁束 Φ=π r^2 B(t) の時間変化 = 起電力 = E·2πr
Bt=B.subs(w,beta*t); E=sp.diff(sp.pi*r**2*Bt,t)/(2*sp.pi*r)
# (4) 表面の電荷 λ（長さ1あたり）に働く周方向の力 λE(a) の，軸まわりのモーメント
N=lam*E.subs(r,a)*a
vals=[{mu0:1.3,lam:0.7,w:2.1,m:0.4,e:0.9,a:1.6,beta:0.8,r:0.5},{mu0:0.6,lam:2.2,w:0.5,m:1.7,e:0.3,a:0.9,beta:3.1,r:0.8}]
R={}
for k,s in enumerate(vals):
    Bn=float(B.subs(s)); mn,en,an=s[m],s[e],s[a]
    # (2) 軸上から打ち出した電子の，軸からの最大距離が a になる v を数値積分で探す
    def rmax(vv):
        wc=en*Bn/mn; f=lambda tt,Y:[Y[2],Y[3],-wc*Y[3],wc*Y[2]]
        so=solve_ivp(f,[0,2*np.pi/wc],[0,0,vv,0],rtol=1e-12,atol=1e-14,dense_output=True)
        Y=so.sol(np.linspace(0,2*np.pi/wc,20001)); return np.hypot(Y[0],Y[1]).max()
    vmax=brentq(lambda vv:rmax(vv)-an,1e-6,10*en*Bn*an/mn,xtol=1e-14)
    # (5) 仕事 ∫ N dθ = ∫ N ω(t) dt を 0 から t1=ω/β まで数値積分
    Nn=float(N.subs(s)); t1=s[w]/s[beta]; Wn=quad(lambda tt: Nn*s[beta]*tt,0,t1)[0]
    # 長さ l=1 の1巻きソレノイドの磁場のエネルギー（L=μ0 π a^2/l，I=K l）
    UL=0.5*float((mu0*sp.pi*a**2).subs(s))*float(K.subs(s))**2
    assert abs(Wn/UL-1)<1e-9
    R[k]=dict(vmax=vmax,W=Wn)
at=lambda key:(lambda s: R[[i for i in range(2) if vals[i] is s][0]][key])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__,[('1','K',K),('1','B',B),('2','v_max',at('vmax')),('3','E(r)',E),('4','N',N),('5','W',at('W'))],vals=vals,tol=1e-6)
