# 斜面上のはね返り：水平・鉛直の座標で放物運動を追い、斜面（直線）との交点を数値的に求めて速度を反射させる
# （斜面に平行・垂直に分ける解説の方法は使わない）
import numpy as np
from scipy.optimize import brentq
def bounces(g,h,th,e,nmax=200):
    n=np.array([np.sin(th),np.cos(th)])          # 斜面の法線（上向き）。斜面：y=-x tanθ（右下がり、O が原点）
    above=lambda p:p[0]*np.sin(th)+p[1]*np.cos(th)
    p=np.array([0.0,h]); v=np.zeros(2); t=0.0
    # 落下して O へ
    tt=np.sqrt(2*h/g); v=np.array([0,-g*tt]); p=np.array([0.0,0.0]); t=tt
    v0=np.linalg.norm(v); out=[(t,p.copy())]; hmax=[]
    for k in range(nmax):
        p=p-above(p)*n; vn=v@n; v=v-(1+e)*vn*n    # 丸め誤差で斜面からずれた分を戻し、垂直成分を -e 倍
        if v@n<1e-13*v0: break
        G=np.array([0,-g]); c=[0.5*(G@n),v@n,above(p)]          # 放物線と直線の交点：s の2次方程式
        c[2]=0.0; s=-c[1]/c[0]                                   # p は斜面上なので根は 0 と -c1/c0
        ss=np.linspace(0,s,2001); hmax.append(max(np.polyval(c,ss)))
        p=p+v*s+0.5*np.array([0,-g])*s*s; v=v+np.array([0,-g])*s; t+=s; out.append((t,p.copy()))
    return v0,out,hmax
g,h,th=9.8,0.7,np.radians(20)
v0,o,hm=bounces(g,h,th,1.0,6)
d=[np.linalg.norm(o[i+1][1]-o[i][1]) for i in range(5)]; print('e=1 gaps',np.array(d)/(8*h*np.sin(th)),'hmax/(h cos)',np.array(hm)/(h*np.cos(th)))
def Ts(g,h,th,e):
    v0,o,_=bounces(g,h,th,e,400); return o[-1][0]-o[0][0], np.linalg.norm(o[-1][1])
for e in [0.3,0.5,0.8]: print(e,Ts(g,h,th,e))
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sets=[dict(g=9.8,h=0.7,θ=np.radians(20),e=0.4,k=3),dict(g=9.8,h=1.3,θ=np.radians(37),e=0.65,k=5)]
B=lambda s,e=1.0,n=8:bounces(s['g'],s['h'],s['θ'],e,n)
check(__file__,[('1','v_0',lambda s:B(s)[0]),('1','t_1',lambda s:B(s)[1][1][0]-B(s)[1][0][0]),('1','OP_1',lambda s:np.linalg.norm(B(s)[1][1][1])),
 ('2','距離',lambda s:np.linalg.norm(B(s)[1][s['k']][1]-B(s)[1][s['k']-1][1])),('2','最も離れる距離',lambda s:B(s)[2][2]),
 ('3','T',lambda s:Ts(s['g'],s['h'],s['θ'],s['e'])[0]),('3','s',lambda s:Ts(s['g'],s['h'],s['θ'],s['e'])[1]),
 ('4','e=1/2 のときの T',lambda s:Ts(s['g'],s['h'],s['θ'],0.5)[0]),('4','e=1/2 のときの s',lambda s:Ts(s['g'],s['h'],s['θ'],0.5)[1])],vals=sets,tol=2e-5)
