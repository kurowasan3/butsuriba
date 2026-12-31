# 粗い斜面上のばね振り子：運動方程式（摩擦の向きを速度の向きで切りかえ，止まるたびに静止摩擦で判定）を数値積分する
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
m,g,k,x=sp.symbols('m g k x',positive=True)
sn,cs,mu,mu_=3/5,4/5,3/10,1/8
def simulate(mn,gn,kn):
    t,X,V=0.0,0.0,0.0; stops=[]; heat=0.0; vmax=0.0; segs=[]
    for _ in range(50):
        Fnf=mn*gn*sn-kn*X                                 # 摩擦以外の力（斜面下向き正）
        if abs(Fnf)<=mu*mn*gn*cs: break                   # 静止摩擦で止まったまま
        sgn=np.sign(Fnf)                                  # 動き出す向き
        f=lambda tt,Y:[Y[1],(mn*gn*sn-kn*Y[0]-sgn*mu_*mn*gn*cs)/mn]
        ev=lambda tt,Y:Y[1] if tt>1e-12 else sgn; ev.terminal=True; ev.direction=-sgn
        s=solve_ivp(f,[0,100*np.sqrt(mn/kn)],[X,0.0],events=ev,rtol=1e-12,atol=1e-14,max_step=np.sqrt(mn/kn)/200)
        vmax=max(vmax,np.abs(s.y[1]).max()); dist=abs(s.y_events[0][0][0]-X)
        heat+=mu_*mn*gn*cs*dist; t+=s.t_events[0][0]; X=s.y_events[0][0][0]; stops.append((t,X))
        if not segs: Tq=s.t_events[0][0]; xs=s.y[0]
        segs.append(s)
    return stops,heat,vmax,X,t
vals=[{m:0.6,g:9.8,k:23.0,x:1.0},{m:2.3,g:9.8,k:7.5,x:1.0}]
R=[]
for s in vals:
    mn,gn,kn=s[m],s[g],s[k]
    stops,heat,vmax,Xf,tf=simulate(mn,gn,kn)
    assert len(stops)==2
    # 下りの単振動の中心：x_1 と出発点 0 の中点，周期：半周期×2
    R.append(dict(xc=stops[0][1]/2,T=2*stops[0][0],x1=stops[0][1],t1=stops[0][0],vmax=vmax,x2=stops[1][1],tf=tf,heat=heat))
    # (5) 静止できる範囲：置いた位置で摩擦以外の力 ≤ 最大摩擦力，を細かく走査して端を読む
    xs=np.linspace(0,2*mn*gn/kn,2000001); ok=np.abs(mn*gn*sn-kn*xs)<=mu*mn*gn*cs
    lo,hi=xs[ok][0],xs[ok][-1]; assert abs(lo-9*mn*gn/(25*kn))<2e-6*mn*gn/kn and abs(hi-21*mn*gn/(25*kn))<2e-6*mn*gn/kn
    assert lo<=Xf<=hi and abs(Xf-3*mn*gn/(5*kn))>0.1*mn*gn/kn       # 止まる位置は範囲の中だが，つり合いの位置ではない
    print({kk:round(float(v),8) for kk,v in R[-1].items()})
at=lambda kk:(lambda s: R[vals.index(s)][kk])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1','x_c',at('xc')),('1','T',at('T')),('2','x_1',at('x1')),('2','時間',at('t1')),('2','最大の速さ',at('vmax')),('3','x_2',at('x2')),
                 ('4','時間',at('tf')),('4','熱',at('heat'))], vals=vals, tol=2e-6)
