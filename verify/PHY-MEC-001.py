# 改題（2026-12-30）：床の上の A が振り子の小球 B に弾性衝突。B の糸がたるむ条件・たるむ角・O を通る質量比
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,M,g,l,r=sp.symbols('m M g l r',positive=True)
v0=sp.sqrt(5*g*l)
vA,V=sp.symbols('v_A V')
s=sp.solve([sp.Eq(m*v0,m*vA+M*V),sp.Eq(m*v0**2,m*vA**2+M*V**2)],[vA,V],dict=True)
Vs=[x[V] for x in s if x[V]!=0][0].subs(M,r*m)
Vs=sp.simplify(Vs); print('V=',Vs)
S0=sp.simplify((r*m*g+r*m*Vs**2/l)); print('S0=',S0)
# (2)(3) 数値で糸の張力を追い、たるむかどうかを r ごとに判定（l=g=1）
def slack(rv):
    V2=float((Vs**2).subs({r:rv,g:1,l:1}))
    ph=np.linspace(0,np.pi,20001)
    w2=V2-2*(1-np.cos(ph))
    ok=w2>=0
    S=w2+np.cos(ph)   # 中心向き：S/M - g cos(ph) = w^2/l（l=g=1）
    return np.any(S[ok]< -1e-12)
rs=np.linspace(0.01,4,4000); bad=np.array([slack(x) for x in rs])
lo=rs[bad].min(); hi=rs[bad].max(); print('slack range approx',lo,hi)
assert abs(lo-1)<2e-3 and abs(hi-(np.sqrt(10)-1))<2e-3
# (4) たるむ点：直接数値で張力 0 の点の高さを求め、式と比べる
al=sp.symbols('alpha')
sinal=sp.solve(sp.Eq(Vs**2, g*l*(2+3*sp.sin(al))) , sp.sin(al))
for rv in (1.3,1.8):
    V2=float((Vs**2).subs({r:rv,g:1,l:1})); ph=np.linspace(0,np.pi,200001); S=V2-2*(1-np.cos(ph))+np.cos(ph)
    k=np.argmax(S<0); sa=-np.cos(ph[k])  # 高さ（O 基準）は -cos(ph)
    assert abs(sa-(20/(1+rv)**2-2)/3)<1e-4
# (5) 放物運動の数値積分で O を通る r を二分法で求める
def miss(rv,full=False):
    V2=20/(1+rv)**2; sa=(V2-2)/3; ca=np.sqrt(1-sa**2); w=np.sqrt(sa)
    x0,y0,vx,vy=ca,sa,-w*sa,w*ca
    t=x0/(-vx); y=y0+vy*t-t*t/2
    # 途中で糸が張らないか（距離 < 1）
    ts=np.linspace(1e-6,t,2000); d=np.hypot(x0+vx*ts,y0+vy*ts-ts**2/2)
    return (y,d.max()) if full else y
a,b=1.01,2.1
for _ in range(80):
    c=(a+b)/2
    if miss(a)*miss(c)<=0: b=c
    else: a=c
r5=(a+b)/2; print('r5 numeric',r5, float(sp.sqrt(30)-sp.sqrt(10)-1))
assert miss(r5,True)[1]<=1+1e-9   # O に着くまで円の内側（糸は張らない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__,[('1','V',sp.sqrt(5*g*l)*2/(1+r)),('1','S_0',S0),('4','sinα',(20/(1+r)**2-2)/3),('5','r',r5)],
      vals=[{m:1.3,g:9.8,l:0.7,r:0.6,'v_0':float(sp.sqrt(5*9.8*0.7))},{m:0.4,g:2.1,l:1.9,r:1.7,'v_0':float(sp.sqrt(5*2.1*1.9))}],tol=1e-6)
