# 台車からとぶおもちゃ：P と Q の間の内力の力積ベクトル J と床からの力積 N を未知数として連立1次方程式を解き、
# 空中は P と Q の運動を数値積分、着地で一体化。(4) は運動エネルギーが E になる u を数値で求め、距離を数値最大化
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar
def jump(m,M,u,a):
    # 未知数 Jx,Jy（Q が P に及ぼす力積）、N（床が Q に及ぼす力積、上向き）、P の速度 (px,py)、Q の速度 qx（qy=0）
    A=np.array([[m,0,-1,0,0,0],[0,m,0,-1,0,0],[0,0,1,0,M,0],[0,0,0,1,0,-1],[1,0,0,0,-1,0],[0,1,0,0,0,0]],float)
    # 行：m px=Jx, m py=Jy, M qx=-Jx, 0=-Jy+N, px-qx=u cos, py-0=u sin
    b=np.array([0,0,0,0,u*np.cos(a),u*np.sin(a)])
    px,py,Jx,Jy,qx,N=np.linalg.solve(A,b); return px,py,qx,N
def flight(m,M,u,a,g):
    px,py,qx,N=jump(m,M,u,a)
    land=lambda t,y:y[1] if t>1e-9 else 1.0; land.terminal=True; land.direction=-1
    s=solve_ivp(lambda t,y:[y[2],y[3],0,-g,y[5],0],[0,100],[0,0,px,py,0,qx],events=land,rtol=1e-12,atol=1e-14,max_step=1e-2)
    xP,yP,vx,vy,xQ,vq=s.y[:,-1]; T=s.t[-1]
    KEb=0.5*m*(vx*vx+vy*vy)+0.5*M*vq*vq
    vf=(m*vx+M*vq)/(m+M); KEa=0.5*(m+M)*vf*vf
    return dict(T=T,rel=xP-xQ,ground=xP,vf=vf,lost=KEb-KEa,px=px,py=py,V=-qx,N=N,KE0=0.5*m*(px*px+py*py)+0.5*M*qx*qx)
def KE0(m,M,u,a): px,py,qx,N=jump(m,M,u,a); return 0.5*m*(px*px+py*py)+0.5*M*qx*qx
def u_of(m,M,a,E): return brentq(lambda u:KE0(m,M,u,a)-E,1e-6,1e3,xtol=1e-14)
def best(m,M,E,g):
    r=minimize_scalar(lambda a:-flight(m,M,u_of(m,M,a,E),a,g)['rel'],bounds=(0.05,1.5),method='bounded',options={'xatol':1e-10}); return r.x,-r.fun
print(flight(1.0,3.0,2.0,0.7,9.8)); print(best(1.0,3.0,1.0,9.8))
for M in [1e3,1e5]: print('M→∞',M,np.degrees(best(1.0,M,1.0,9.8)[0]))
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sets=[dict(m=0.4,M=1.5,u=3.0,α=0.8,g=9.8,E=2.0),dict(m=1.1,M=0.9,u=1.7,α=0.45,g=9.8,E=0.6)]
F=lambda s:flight(s['m'],s['M'],s['u'],s['α'],s['g'])
exact=[('1','V',lambda s:F(s)['V']),('1','P の速度の水平成分',lambda s:F(s)['px']),('1','P の速度の鉛直成分',lambda s:F(s)['py']),('1','床からの力積',lambda s:F(s)['N']),
 ('2','時間',lambda s:F(s)['T']),('2','Q の上の距離',lambda s:F(s)['rel']),('2','床に対する P の水平移動距離',lambda s:F(s)['ground']),
 ('3','Q の速度',lambda s:F(s)['vf']),('3','失われた力学的エネルギー',lambda s:F(s)['lost']),('4','u^2',lambda s:u_of(s['m'],s['M'],s['α'],s['E'])**2),
 ('4','距離の最大値',lambda s:best(s['m'],s['M'],s['E'],s['g'])[1])]
check(__file__,exact,vals=sets,tol=1e-6,skip={('4','tan α'):'最大の位置は平らなので下で tol=1e-4'})
check(__file__,[('4','tan α',lambda s:np.tan(best(s['m'],s['M'],s['E'],s['g'])[0]))],vals=sets,tol=1e-4,skip={(a,b):'上で比べた' for a,b,_ in exact})
