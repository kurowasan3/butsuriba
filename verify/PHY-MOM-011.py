# 動く台の斜面への衝突：接触を「押し込みは硬さ K、戻りは硬さ K/e²」の線形ばね（戻りの速さの比が e になる接触模型）
# で表し、小球（2次元）と台（水平だけ）を数値積分する。床が台に及ぼす力は接触力の鉛直成分を積分する（重力は衝突中無視）
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
def collide(m,M,v,th,e,K=1e9):
    n=np.array([-np.sin(th),np.cos(th)])     # 斜面の外向き法線
    Ku=K/e**2
    st={'dmax':0.0}
    def force(d,dd):
        if dd>=0 or d<=0:                         # 押し込み中（d 増加）
            if d>st['dmax']: st['dmax']=d
            if dd>=0: return K*max(d,0)
        d0=st['dmax']*(1-K/Ku); return Ku*max(d-d0,0)
    def f(t,y):
        x,yb,vx,vy,X,VX,Imp=y
        d=-((np.array([x,yb])-np.array([X,0]))@n)   # 押し込み量（斜面の下に入った深さ）
        dd=-((np.array([vx,vy])-np.array([VX,0]))@n)
        F=force(d,dd) if d>0 else 0.0
        fb=F*n                                     # 小球が受ける力
        return [vx,vy,fb[0]/m,fb[1]/m,VX,-fb[0]/M,F*n[1]]   # 最後：床が台に及ぼす力（接触力の鉛直成分を打ち消す）
    T=40*np.pi*np.sqrt(min(m,M)/K)*max(1,1/e)
    ev=lambda t,y:(-((np.array(y[:2])-np.array([y[4],0]))@n))+1e-15 if t>1e-12 else 1; ev.terminal=True; ev.direction=-1
    s=solve_ivp(f,[0,T],[0,0,0,-v,0,0,0],method='DOP853',rtol=1e-10,atol=1e-16,max_step=np.sqrt(min(m,M)/K)/30,events=ev)
    x,yb,vx,vy,X,VX,Imp=s.y[:,-1]
    J=m*np.hypot(vx,vy+v); return dict(J=J,V=VX,I=Imp,vx=vx,vy=vy)
r=collide(1.0,3.0,2.0,0.5,0.6); print(r)
def e_horiz(m,M,th): return brentq(lambda e:collide(m,M,1.0,th,e)['vy'],0.05,1.0,xtol=1e-12)
print('e for horizontal',e_horiz(1.0,3.0,0.5),(1+1/3)*np.tan(0.5)**2)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sets=[dict(m=0.3,M=1.2,g=9.8,h=0.5,θ=0.45,e=0.7),dict(m=1.0,M=1.5,g=9.8,h=0.2,θ=0.6,e=0.35)]
C=lambda s,e=None:collide(s['m'],s['M'],np.sqrt(2*s['g']*s['h']),s['θ'],s['e'] if e is None else e)
def eh(s): return e_horiz(s['m'],s['M'],s['θ'])
def lost(s):
    r=C(s,eh(s)); v=np.sqrt(2*s['g']*s['h']); return 0.5*s['m']*v*v-0.5*s['m']*(r['vx']**2+r['vy']**2)-0.5*s['M']*r['V']**2
def tanmax(s):   # 水平にはね返るための e が 1 になる角
    return np.tan(brentq(lambda th:collide(s['m'],s['M'],1.0,th,1.0)['vy'],0.05,1.2,xtol=1e-12))
check(__file__,[('1','J',lambda s:C(s)['J']),('1','V',lambda s:C(s)['V']),('1','I',lambda s:C(s)['I']),('2','e',eh),
 ('2','小球の速さ',lambda s:abs(C(s,eh(s))['vx'])),('2','V',lambda s:C(s,eh(s))['V']),('3','失われた力学的エネルギー',lost),('4','tan θ の上限',tanmax)],vals=sets,tol=1e-4)   # 接触模型の硬さが有限なので 1e-4
