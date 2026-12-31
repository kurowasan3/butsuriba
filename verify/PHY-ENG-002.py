# 棒に通した輪と滑車・ばね：束縛つきの運動方程式（ラグランジュの方法でなく力のつり合いから）を数値積分して確かめる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
m,g,a,y,v,k=sp.symbols('m g a y v k',positive=True)
# (1) 糸の長さ一定：PA の長さ ℓ(y)=sqrt(a^2+y^2)，ばねの伸び = ℓ(y)-a，上端の速さ = dℓ/dt = ℓ'(y) v
ell=sp.sqrt(a**2+y**2); x_=ell-a; w_=sp.diff(ell,y)*v
def sim(mn,gn,an):
    kn=6*mn*gn/an
    def f(t,Y):                                       # A の鉛直方向：m y'' = m g - T sinβ（T=k(ℓ-a)，sinβ=y/ℓ は糸の鉛直成分の割合）
        yy=Y[0]; L=np.hypot(an,yy); T=kn*(L-an); return [Y[1], gn - T*yy/L/mn]
    low=lambda t,Y:Y[1] if t>1e-9 else 1.0; low.direction=-1; low.terminal=True
    return solve_ivp(f,[0,100*np.sqrt(an/gn)],[0,0],events=low,rtol=1e-12,atol=1e-14,dense_output=True), kn
vals=[{m:0.7,g:9.8,a:0.45,y:0.3,v:1.3},{m:1.9,g:9.8,a:1.6,y:2.1,v:0.6}]
R=[]
for s in vals:
    so,kn=sim(s[m],s[g],s[a]); t1=so.t_events[0][0]; y1=so.sol(t1)[0]
    tA=brentq(lambda t:so.sol(t)[0]-s[a],0,t1); vA=so.sol(tA)[1]
    L1=np.hypot(s[a],y1); T=kn*(L1-s[a]); N=T*s[a]/L1; acc=(s[m]*s[g]-T*y1/L1)/s[m]
    assert acc<0                                      # 下向きを正にとったので，負＝上向き
    # 戻ってくる高さ：その後も積分して y の最小値
    so2=solve_ivp(lambda t,Y:[Y[1], s[g]-kn*(np.hypot(s[a],Y[0])-s[a])*Y[0]/np.hypot(s[a],Y[0])/s[m]],[t1,3*t1],so.sol(t1),rtol=1e-12,atol=1e-14,max_step=t1/2000)
    assert abs(so2.y[0].min())<1e-6*s[a]
    R.append(dict(vA=vA,y1=y1,T=T,N=N,acc=-acc))
    print({kk:round(float(x),8) for kk,x in R[-1].items()})
at=lambda kk:(lambda s: R[vals.index(s)][kk])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1','x',x_),('1','w',w_),('2','v',at('vA')),('3','y_1',at('y1')),('4','T',at('T')),('4','N',at('N')),('4','加速度の大きさ',at('acc'))], vals=vals, tol=1e-7)
