# 直交する電場（+y）と磁場（+z）の中の荷電粒子：運動方程式を数値積分して，周期・中心・速さ・変位を読み取る
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
m,q,E,B,t,v0=sp.symbols('m q E B t v_0',positive=True)
# (1) 力のつり合い q E ŷ + q (w x̂)×(B ẑ) = 0 を解く
w=sp.symbols('w'); W=sp.solve(sp.Eq(q*E+(sp.Matrix([w,0,0]).cross(sp.Matrix([0,0,B]))*q)[1],0),w)[0]; print('w =',W)
def run(mn,qn,En,Bn,vx,vy,Tend):
    f=lambda t,Y:[Y[2],Y[3],qn/mn*(Y[3]*Bn),qn/mn*(En-Y[2]*Bn)]
    return solve_ivp(f,[0,Tend],[0,0,vx,vy],rtol=1e-12,atol=1e-14,dense_output=True)
vals=[{m:0.8,q:1.7,E:2.3,B:1.1,t:0.9},{m:2.6,q:0.5,E:0.7,B:1.9,t:13.0}]
R=[]
for s in vals:
    mn,qn,En,Bn=s[m],s[q],s[E],s[B]; wn=En/Bn
    sol=run(mn,qn,En,Bn,2*wn*np.cos(np.pi/3),2*wn*np.sin(np.pi/3),60*mn/(qn*Bn)+3*s[t])
    # 周期：速度がはじめと同じに戻る最初の時刻（v_x の極値の並びから）
    g=lambda tt: sol.sol(tt)[2]-sol.sol(0)[2]
    ts=np.linspace(1e-3*mn/(qn*Bn),20*mn/(qn*Bn),40001); gv=np.array([g(x) for x in ts])
    roots=[brentq(g,ts[i],ts[i+1],xtol=1e-14) for i in range(len(ts)-1) if gv[i]*gv[i+1]<0]
    Tn=[r for r in roots if abs(sol.sol(r)[3]-sol.sol(0)[3])<1e-7*wn][0]
    # 動く観測者から見た軌道の中心と半径
    tt=np.linspace(0,Tn,20001,endpoint=False); Y=sol.sol(tt); xr,yr=Y[0]-wn*tt,Y[1]
    c=(xr.mean(),yr.mean()); rho=np.hypot(xr-c[0],yr-c[1]); assert rho.std()<1e-8*rho.mean()
    # 時刻 t の中心：t を中心とする1周期の平均位置
    t0=s[t]+Tn; tt2=t0-Tn/2+(np.arange(20000)+0.5)*Tn/20000; Y2=sol.sol(tt2); ct=(Y2[0].mean(),Y2[1].mean())
    ct=(ct[0]-wn*Tn,ct[1])                           # t0=t+T にとったので，中心の速度 w×T をもどす
    sp_=np.hypot(Y[2],Y[3]); i=np.argmax(sp_)
    R.append(dict(rho=rho.mean(),T=Tn,cx=ct[0],cy=ct[1],vmax=sp_.max(),vmin=sp_.min(),ymax=Y[1][i],disp=np.hypot(*(sol.sol(Tn)[:2])),
                  vavg=np.hypot(*(sol.sol(Tn)[:2]))/Tn, dK=0.5*mn*(sp_[i]**2-4*wn**2), work=qn*En*Y[1][i]))
    assert abs(R[-1]['dK']-R[-1]['work'])<1e-7*R[-1]['work']
    # (5) v_x が負になる瞬間がある v_0 の境目
    def minvx(v):
        so=run(mn,qn,En,Bn,v,0,2*np.pi*mn/(qn*Bn)); return so.sol(np.linspace(0,2*np.pi*mn/(qn*Bn),4001))[2].min()
    vb=brentq(lambda v: minvx(v)+1e-12, 1.2*wn, 4*wn, xtol=1e-12); assert abs(vb/(2*wn)-1)<1e-5 and minvx(1.9*wn)>0 and minvx(0.0)>-1e-9
    print('rho=%.8g T=%.8g vmax/w=%.8f vmin/w=%.8f'%(R[-1]['rho'],Tn,R[-1]['vmax']/wn,R[-1]['vmin']/wn))
at=lambda k:(lambda s: R[vals.index(s)][k])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1','w',W),('2','ρ',at('rho')),('2','T',at('T')),('2','中心のx座標',at('cx')),('2','中心のy座標',at('cy')),
                 ('3','最大の速さ',at('vmax')),('3','最小の速さ',at('vmin')),('3','y',at('ymax')),('4','変位',at('disp')),('4','平均の速度',at('vavg'))],
      vals=vals, tol=2e-6)
