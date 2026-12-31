# 動ける三角台：斜面上は「小球・台の運動方程式＋拘束（斜面上にいる）」を毎時刻の連立1次方程式で解いて積分し、
# 頂上を越えた後は小球の放物運動と台の等速運動を積分して右の斜面との交点を求める（運動量・エネルギー保存の式は使わない）
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
def acc(m,M,g,th):
    s,c=np.sin(th),np.cos(th)
    A=np.array([[m,0,0,s],[0,m,0,-c],[0,0,M,-s],[s,-c,-s,0]],float); b=np.array([0,-m*g,0,0])
    return np.linalg.solve(A,b)            # ax, ay, AX, N（一定）
def climb(m,M,g,th,v0,H=np.inf):
    ax,ay,AX,N=acc(m,M,g,th); assert N>0
    f=lambda t,y:[y[1],ax,y[3],ay,y[5],AX]             # x,vx,y,vy,X,VX
    top=lambda t,y:y[2]-H; top.terminal=True; top.direction=1
    stop=lambda t,y:(y[1]-y[5])*np.cos(th)+y[3]*np.sin(th); stop.terminal=True; stop.direction=-1   # 台に対する斜面方向の速度が 0
    s=solve_ivp(f,[0,1e3],[0,v0*np.cos(th),0,v0*np.sin(th),0,0],events=[top,stop],rtol=1e-12,atol=1e-14,max_step=v0/g/2000)   # 頂上の高さを一瞬だけ越える場合も見逃さない
    return s.y[:,-1],(len(s.t_events[0])>0)
def hmax(m,M,g,th,v0): y,_=climb(m,M,g,th,v0); return y[2],y[5]
def at_top(m,M,g,th,v0,H):
    y,ok=climb(m,M,g,th,v0,H); assert ok
    x,vx,yy,vy,X,VX=y; w=np.hypot(vx-VX,vy); return w,VX,y
def land(m,M,g,th,v0,H):
    w,U,y=at_top(m,M,g,th,v0,H); x,vx,yy,vy,X,VX=y; x0=x-X     # 頂上の、台に対する位置
    f=lambda t,z:[z[1],0,z[3],-g,z[5],0]
    hit=lambda t,z:(z[2]-H)+((z[0]-z[4])-x0)*np.tan(th) if t>1e-12 else 1.0; hit.terminal=True; hit.direction=-1   # 右の斜面 y=H-(x-x0)tanθ（台に対して）
    s=solve_ivp(f,[0,1e3],[x,vx,yy,vy,X,VX],events=hit,rtol=1e-12,atol=1e-14)
    z=s.y[:,-1]; dx=(z[0]-z[4])-x0; return dx/np.cos(th), z
m,M,g,th,v0=1.0,2.0,9.8,np.radians(30),5.0
print('hmax',hmax(m,M,g,th,v0)); print('top',at_top(m,M,g,th,v0,0.8)[:2]); print('s',land(m,M,g,th,v0,0.8)[0])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sets=[dict(m=1.0,M=2.0,g=9.8,θ=np.radians(30),v_0=5.0,H=0.8),dict(m=0.7,M=0.5,g=9.8,θ=np.radians(40),v_0=4.2,H=0.45)]
for s_ in sets: s_['w']=at_top(s_['m'],s_['M'],s_['g'],s_['θ'],s_['v_0'],s_['H'])[0]   # (2) の U・(3) の s の式に入る w はシミュレーションの値
P=lambda s_:(s_['m'],s_['M'],s_['g'],s_['θ'])
def vlow(s_): return brentq(lambda v:hmax(*P(s_),v)[0]-s_['H'],1e-3,1e3,xtol=1e-13)**2
def vhigh(s_): return brentq(lambda v:land(*P(s_),v,s_['H'])[0]-s_['H']/np.sin(s_['θ']),np.sqrt(vlow(s_))*1.001,1e2,xtol=1e-13)**2
check(__file__,[('1','h_max',lambda s_:hmax(*P(s_),s_['v_0'])[0]),('1','台の速さ',lambda s_:hmax(*P(s_),s_['v_0'])[1]),
 ('1','何倍か',lambda s_:hmax(*P(s_),s_['v_0'])[0]/(s_['v_0']**2/(2*s_['g']))),
 ('2','w',lambda s_:s_['w']),('2','U',lambda s_:at_top(*P(s_),s_['v_0'],s_['H'])[1]),('3','s',lambda s_:land(*P(s_),s_['v_0'],s_['H'])[0]),
 ('4','v_0^2 の下限',vlow),('4','v_0^2 の上限',vhigh)],vals=sets,tol=1e-7)
