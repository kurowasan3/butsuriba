# べき乗則の斥力：運動方程式を数値積分して最接近距離・2体の運動・振動の周期を求める（解説のエネルギー式は使わない）
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq
def closest(K,n,m,v,M=None,x0=None):
    # B（質量 m）が速さ v で A に向かう。M=None なら A は固定。最接近距離を返し、遠ざかった後の速度も返す
    x0=x0 or 3000*(K/(m*v*v))**(1/(n-1))
    if M is None:
        f=lambda t,y:[y[1],K/y[0]**n/m]
        ev=lambda t,y:y[1]; ev.terminal=True
        s=solve_ivp(f,[0,1e3*x0/v],[x0,-v],events=ev,rtol=1e-11,atol=1e-14); return s.y[0,-1],None
    f=lambda t,y:[y[2],y[3],-K/(y[1]-y[0])**n/M,K/(y[1]-y[0])**n/m]
    ev=lambda t,y:y[3]-y[2]; ev.terminal=True
    s=solve_ivp(f,[0,1e3*x0/v],[0,x0,0,-v],events=ev,rtol=1e-11,atol=1e-14); r=s.y[1,-1]-s.y[0,-1]
    s2=solve_ivp(f,[0,4e3*x0/v],s.y[:,-1],rtol=1e-11,atol=1e-14); return r,(s2.y[2,-1],s2.y[3,-1])
# (2) 測定値の作り方を確かめる：n=4, K=2.16e-8 で r(0.30)=0.020, r(0.30*2√2)=0.010
Kt,nt=2.16e-8,4
r1=closest(Kt,nt,0.020,0.30)[0]; r2=closest(Kt,nt,0.020,0.30*2*np.sqrt(2))[0]; print('r1,r2',r1,r2)
# 測定値から n を逆に求める：v^2 r^(n-1) が一定になる n をシミュレーションで探す
nfit=brentq(lambda n:closest(1e-8,n,0.02,0.3)[0]/closest(1e-8,n,0.02,0.3*2*np.sqrt(2))[0]-2.0,2.0,6.0,xtol=1e-9); print('n fit',nfit)
Kfit=brentq(lambda K:closest(K,4,0.020,0.30)[0]-0.020,1e-9,1e-7,xtol=1e-16); print('K fit',Kfit)
r3,vel=closest(Kfit,4,0.020,0.30,M=0.020); print('r3 (M=m)',r3,'final v',vel)
assert abs(vel[0]+0.30)<1e-4 and abs(vel[1])<1e-4
def period(K,n,m,D,flip=False):
    f=lambda t,y:[y[1],(K/(D+y[0])**n-K/(D-y[0])**n)/m*(-1 if flip else 1)]
    w=np.sqrt(2*n*K/D**(n+1)/m); A=1e-4*D
    s=solve_ivp(f,[0,20*2*np.pi/w],[A,0],rtol=1e-11,atol=1e-16,dense_output=True)
    if flip: return s
    t=np.linspace(0,20*2*np.pi/w,200001); y=s.sol(t)[0]; z=t[1:][(y[:-1]<0)&(y[1:]>=0)]; return np.mean(np.diff(z))
Tn=period(Kfit,4,0.020,0.020); print('T',Tn)
sf=period(Kfit,4,0.020,0.020,True); print('flip: |x| grows to',abs(sf.y[0]).max())

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sets=[dict(K=1.3e-8,n=3.0,m=0.015,r=0.012,x=0.02,M=0.04,r_1=0.02,D=0.025,v_1=0.4),dict(K=2.0e-9,n=4.5,m=0.03,r=0.006,x=0.011,M=0.01,r_1=0.013,D=0.017,v_1=0.2)]
U=lambda s:quad(lambda x:s['K']/x**s['n'],s['x'],np.inf,epsabs=0,epsrel=1e-12)[0]
vv=lambda s:brentq(lambda v:closest(s['K'],s['n'],s['m'],v)[0]-s['r'],1e-4,1e3,xtol=1e-14)
def r3f(s):   # r_1 を与える K を作り、A を自由にして最接近距離
    K=brentq(lambda K:closest(K,s['n'],s['m'],s['v_1'])[0]-s['r_1'],1e-14,1e-3,xtol=1e-20,rtol=1e-13); return closest(K,s['n'],s['m'],s['v_1'],M=s['M'])[0]
def Tv(s):
    K=brentq(lambda K:closest(K,s['n'],s['m'],s['v_1'])[0]-s['r_1'],1e-14,1e-3,xtol=1e-20,rtol=1e-13); return period(K,s['n'],s['m'],s['D'])
R='有効数字2桁に丸めた値（下の check で tol=3e-2 で比べる）'
exact=[('1','U(x)',U),('1','v',vv),('2','n',lambda s:nfit),('3','r_3',r3f),('4','T',lambda s:period(s['K'],s['n'],s['m'],s['D'])),('4','v_1, r_1 で表した T',Tv)]
rounded=[('2','K（N·m⁴）',lambda s:Kfit),('3','r_3 の値',lambda s:r3*100),('4','T の値',lambda s:Tn)]
check(__file__,exact,vals=sets,tol=1e-5,skip={(a,b):R for a,b,_ in rounded})
check(__file__,rounded,vals=sets,tol=3e-2,skip={(a,b):'上の check で比べた' for a,b,_ in exact})
