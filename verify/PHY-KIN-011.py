# 黄信号のジレンマ区間：止まる／通過するを運動方程式の数値積分で判定し、境目の x を二分法で求める（公式は使わない）
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar
def stop_dist(v,tau,beta):
    acc=lambda t:0.0 if t<tau else -beta
    ev=lambda t,y:y[1] if t>tau else 1.0; ev.terminal=True; ev.direction=-1
    s=solve_ivp(lambda t,y:[y[1],acc(t)],[0,tau+10*v/beta+10],[0,v],events=ev,rtol=1e-12,atol=1e-12,max_step=tau/50)
    return s.y[0,-1]
from functools import lru_cache
@lru_cache(None)
def traj(v,tau,alpha=0.0):         # 一定の速さ（反応時間の後は加速度 alpha）で走るときの位置 x(t)（0≦t≦60）
    return solve_ivp(lambda t,y:[y[1],0.0 if t<tau else alpha],[0,60],[0,v],rtol=1e-12,atol=1e-12,max_step=tau/50,dense_output=True).sol
run_dist=lambda v,Y,tau,alpha=0.0:traj(v,tau,alpha)(Y)[0]
xs=lambda v,tau,beta:stop_dist(v,tau,beta)                 # 止まるまでに進む距離以上離れていれば止まれる
xp=lambda v,Y,w,tau,alpha=0.0:run_dist(v,Y,tau,alpha)-w      # 時間 Y で進む距離から w を引いた位置まで通過できる
def Ylow(v,tau,beta,w):   # ジレンマ区間が消える Y の最小値
    d=xs(v,tau,beta); return brentq(lambda Y:xp(v,Y,w,tau)-d,tau*1.0001,59,xtol=1e-12)
tau,beta,w=1.0,4.0,18.0
r=minimize_scalar(lambda v:Ylow(v,tau,beta,w),bounds=(2,40),method='bounded',options={'xatol':1e-7}); print('v*',r.x,'Ymin',r.fun)
print('v=20:',xs(20,tau,beta),xp(20,4.0,w,tau),xp(20,4.0,w,tau,2.0))
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sets=[dict(v=15.0,τ=0.8,β=5.0,Y=3.5,w=20.0),dict(v=9.0,τ=1.2,β=3.0,Y=4.2,w=12.0)]
vs=lambda s:minimize_scalar(lambda v:Ylow(v,s['τ'],s['β'],s['w']),bounds=(0.5,80),method='bounded',options={'xatol':1e-9})
exact=[('1','x_s',lambda s:xs(s['v'],s['τ'],s['β'])),('2','x_p',lambda s:xp(s['v'],s['Y'],s['w'],s['τ'])),('3','Y の下限',lambda s:Ylow(s['v'],s['τ'],s['β'],s['w'])),
 ('4','Y_min',lambda s:vs(s).fun),('4','Y_min の値',lambda s:r.fun),('5','ジレンマ区間の長さ',lambda s:xs(20,tau,beta)-xp(20,4.0,w,tau)),('5','通過できる x の最大値',lambda s:xp(20,4.0,w,tau,2.0))]
loose=[('4','v^*',lambda s:vs(s).x),('4','v^* の値',lambda s:r.x)]   # 最小の位置は平らなので精度が落ちる
check(__file__,exact,vals=sets,tol=1e-7,skip={(a,b):'最小の位置：下で tol=1e-4 で比べる' for a,b,_ in loose})
check(__file__,loose,vals=sets,tol=1e-4,skip={(a,b):'上で比べた' for a,b,_ in exact})
