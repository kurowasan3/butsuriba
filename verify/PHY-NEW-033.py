# PHY-NEW-033: 揚力 F = k R(v) を受けるボールの運動を数値積分で確かめる
import numpy as np, sympy as sp, sys, pathlib
from scipy.integrate import solve_ivp
mv,kv,gv=0.3,1.7,9.8
def f(t,s):
    x,y,vx,vy=s
    return [vx,vy,kv/mv*(-vy),kv/mv*vx-gv]
# (1) 水平に V=mg/k で打ち出すと直進
V=mv*gv/kv
s=solve_ivp(f,[0,3],[0,0,V,0],rtol=1e-11,atol=1e-12)
assert abs(s.y[1,-1])<1e-8
# (3)(4)(5) 静かに放す
ev=lambda t,s: s[1]+mv**2*gv/kv**2; ev.terminal=True; ev.direction=-1
s=solve_ivp(f,[0,10],[0,0,0,0],rtol=1e-11,atol=1e-13,events=ev,dense_output=True)
tl=s.t_events[0][0]; xl=s.y_events[0][0][0]
tt=np.linspace(0,2*np.pi*mv/kv,20001); Y=s.sol(tt) if False else None
s2=solve_ivp(f,[0,2*np.pi*mv/kv],[0,0,0,0],rtol=1e-11,atol=1e-13,dense_output=True)
yy=s2.sol(tt); i=np.argmin(yy[1]); D=-yy[1,i]; vlow=np.hypot(yy[2,i],yy[3,i])
# 円運動の半径：観測者から見た速度 u=v-V の大きさ一定と曲率
u=np.hypot(yy[2]-V,yy[3]); assert np.ptp(u)<1e-7
ang=np.unwrap(np.arctan2(yy[3],yy[2]-V)); omega=(ang[-1]-ang[0])/tt[-1]
radius=u[0]/omega
m,k,g=sp.symbols('m k g',positive=True)
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
from anscheck import check
vals={m:mv,k:kv,g:gv}
check(__file__,[('1','V',V),('2','角速度',omega),('2','半径',radius),('3','D',D),('4','t',tl),('4','水平距離',xl),('5','速さ',vlow)],vals=vals,tol=1e-5)
