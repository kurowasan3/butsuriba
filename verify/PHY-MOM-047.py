# PHY-MOM-047: ピストンと容器の運動を断熱の圧力で数値積分する
import numpy as np, sympy as sp, sys, pathlib
from scipy.integrate import solve_ivp
def run(n,R,T0,m,M,L,S=0.01):
    V0=S*L/8; p0=n*R*T0/V0
    def f(t,y):
        xp,xc,vp,vc=y            # 右向き正
        V=S*(L/8+xp-xc); p=p0*(V0/V)**(5/3)
        return [vp,vc,p*S/m,-p*S/M]
    hit=lambda t,y: (y[0]-y[1])-7*L/8; hit.terminal=True; hit.direction=1
    s=solve_ivp(f,[0,1e3],[0,0,0,0],rtol=1e-12,atol=1e-14,events=hit)
    xp,xc,vp,vc=s.y_events[0][0]
    T1=T0*(V0/(S*L))**(2/3)
    W=0.5*m*vp**2+0.5*M*vc**2
    # 弾性衝突：相対速度を反転（運動量0は保たれる）
    stop=lambda t,y: y[2]-y[3]; stop.terminal=True; stop.direction=1
    s2=solve_ivp(f,[0,1e3],[xp,xc,-vp,-vc],rtol=1e-12,atol=1e-14,events=stop)
    y2=s2.y_events[0][0]; pos=L/8+y2[0]-y2[1]
    T2=T0*(V0/(S*pos))**(2/3)
    return dict(T1=T1,W=W,v=vp,V=-vc,d=-xc,pos=pos,T2=T2,vfin=(m*vp+M*vc)/(m+M))
sets=[dict(n=0.02,R=8.31,T_0=300.,m=0.5,M=2.0,L=0.6),dict(n=0.05,R=8.31,T_0=450.,m=1.3,M=0.9,L=1.1)]
k=lambda key:(lambda v: run(v['n'],v['R'],v['T_0'],v['m'],v['M'],v['L'])[key])
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
from anscheck import check
check(__file__,[('1','T_1',k('T1')),('1','W',k('W')),('2','v',k('v')),('2','V',k('V')),('3','距離',k('d')),('4','速さ',k('vfin')),('4','熱',k('W')),('5','左端からの距離',k('pos')),('5','温度',k('T2'))],vals=sets,tol=1e-6)
