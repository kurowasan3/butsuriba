# 伸びるゴムひもの上のアリ：床から見た速度 dx/dt=(ひもの点の速度)±(はう速さ) を数値積分し、
# 出会い・追いつき・到着をイベントで求める（φ=x/ℓ の方法は使わない）
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
def string_v(x,t,u,L): return u*x/(L+u*t)          # 一様に伸びる：ひもの点の速度は O からの距離に比例し、P で u
def run(u,L,c,t0=None,speedB=1.0,Bfrom='P',tmax=None):
    tmax=tmax or 50*L/u*np.exp(u/c)
    def f(t,y):
        xa,xb=y; vb=0.0
        if Bfrom=='P': vb=string_v(xb,t,u,L)-speedB*c
        elif t>=t0: vb=string_v(xb,t,u,L)+speedB*c
        else: vb=0.0
        return [string_v(xa,t,u,L)+c,vb]
    meet=lambda t,y:y[1]-y[0]; meet.terminal=True; meet.direction=-1 if Bfrom=='P' else 1   # 追う場合ははじめ負で、0 を上向きに横切る
    endA=lambda t,y:y[0]-(L+u*t); endA.terminal=True
    xb0=L if Bfrom=='P' else 0.0
    s=solve_ivp(f,[0,tmax],[0.0,xb0],events=[meet,endA],rtol=1e-12,atol=1e-14,max_step=(t0 or L/u)/20)
    return s
def TA(u,L,c): return run(u,L,c,t0=1e9,Bfrom='O').t_events[1][0]
def meetP(u,L,c): s=run(u,L,c); return s.t_events[0][0],s.y_events[0][0][0]
def chase(u,L,c,t0): s=run(u,L,c,t0=t0,speedB=2.0,Bfrom='O'); return (s.t_events[0][0] if len(s.t_events[0]) else None)
u,L,c=1.0,1.0,0.6
print('TA',TA(u,L,c),'meet',meetP(u,L,c),'chase t0=0.3',chase(u,L,c,0.3))
tm=meetP(u,L,c)[0]
assert chase(u,L,c,tm*0.98) is not None and chase(u,L,c,tm*1.02) is None
# u→0 の極限：t_c/t0 → 2
print('u small:',chase(1e-4,1.0,0.6,0.5)/0.5)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sets=[dict(u=1.0,L=1.0,c=0.6,x=0.4,t=0.7,t_0=0.3),dict(u=0.35,L=2.2,c=0.5,x=1.1,t=2.5,t_0=1.4)]
def phi(s):
    r=run(s['u'],s['L'],s['c'],t0=1e9,Bfrom='O',tmax=s['t']); return r.y[0,-1]/(s['L']+s['u']*s['t'])
def tlim(s):   # 追いつける t_0 の上限：A が P に着く前に追いつけるかどうかの境目を二分法で
    tA=TA(s['u'],s['L'],s['c']); return brentq(lambda t0:1 if chase(s['u'],s['L'],s['c'],t0) is not None else -1,1e-3*tA,0.999*tA,xtol=1e-10)
check(__file__,[('1','ひもの点の速度',lambda s:string_v(s['x'],s['t'],s['u'],s['L'])),('1','A の速度',lambda s:string_v(s['x'],s['t'],s['u'],s['L'])+s['c']),
 ('2','φ',phi),('2','T_A',lambda s:TA(s['u'],s['L'],s['c'])),('3','t_m',lambda s:meetP(s['u'],s['L'],s['c'])[0]),('3','x_m',lambda s:meetP(s['u'],s['L'],s['c'])[1]),
 ('4','t_c',lambda s:chase(s['u'],s['L'],s['c'],s['t_0'])),('4','t_0 の上限',tlim)],vals=sets,tol=1e-6)
