# O20062-1 : 一様磁場中の荷電粒子にソレノイドの磁束変化で力積を与える
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
q,m,B0,b,r0,dB,R=sp.symbols('q m B0 b r0 DeltaB R',positive=True)
# (1) 誘導電場の力積: 起電力(反時計回り正) = -pi b^2 * dB1/dt ; E_theta = V/(2 pi r)
delta=sp.symbols('delta')  # 外部磁場(ソレノイド内部の追加分)の変化量(符号付き)
J_theta=lambda r,dl: -q*b**2*dl/(2*r)   # theta方向(反時計回り)の力積
v0=sp.simplify(J_theta(r0,-dB)/m); print('(1) v0 =',v0)
rho=sp.simplify(m*v0/(q*B0)); print('(2) rho=',rho,' R=r0+2rho=',sp.expand(r0+2*rho))
Rq=r0+2*rho
# (3) Qでは速度 -y (= -theta方向), 大きさ v0. 止めるには theta方向力積 +m v0
d3=sp.solve(sp.Eq(J_theta(Rq,delta),m*v0),delta)[0]
print('(3) delta =',sp.factor(d3),' ; -dB*R/r0 =',sp.simplify(d3+dB*Rq/r0))
# (4) 増加させた場合 rho 同じ, 中心 (r0-rho,0)
# 数値検証
def sim(qv,mv,B0v,bv,r0v,deltas,tswitch,T,dt=1e-4):
    # deltas: list of (t_start, dB_signed) ; ramp over dt
    def Eth(r,t):
        s=0.0
        for (ts,dl) in deltas:
            if ts<=t<ts+dt: s+=dl/dt
        return -bv**2*s/(2*r)
    def f(t,y):
        x,yy,vx,vy=y; r=np.hypot(x,yy); e=Eth(r,t)
        Ex=-e*yy/r; Ey=e*x/r
        ax=qv/mv*(Ex+vy*B0v); ay=qv/mv*(Ey-vx*B0v)
        return [vx,vy,ax,ay]
    ts=sorted(set([0]+[d[0] for d in deltas]+[d[0]+dt for d in deltas]+[T]))
    y=[r0v,0,0,0]; traj=[]
    for a,c in zip(ts[:-1],ts[1:]):
        s=solve_ivp(f,(a,c),y,rtol=1e-10,atol=1e-12,max_step=(c-a)/50)
        y=s.y[:,-1]; traj.append(s)
    return y,traj
qv,mv,B0v,bv,r0v,dBv=1.0,1.0,1.0,0.5,1.0,2.0
v0n=qv*bv**2*dBv/(2*mv*r0v); rhon=mv*v0n/(qv*B0v); Rn=r0v+2*rhon
Th=np.pi*mv/(qv*B0v)
y,_=sim(qv,mv,B0v,bv,r0v,[(0,-dBv)],None,1e-3)
print('num v after kick',y[2:],' theory (0,',v0n,')')
y,_=sim(qv,mv,B0v,bv,r0v,[(0,-dBv)],None,Th+1e-4/2)
print('num pos at half period',y[:2],' theory R=',Rn)
d3n=float(d3.subs({q:qv,m:mv,B0:B0v,b:bv,r0:r0v,dB:dBv}))
y,_=sim(qv,mv,B0v,bv,r0v,[(0,-dBv),(Th,d3n)],None,Th+1e-4+0.5)
print('after second kick, velocity',y[2:],' pos',y[:2],' delta3=',d3n,' -dB R/r0=',-dBv*Rn/r0v)
# (4) 判定: 増加 dB で最近接距離
for dBv4 in [0.5,1.5,2.5,3.5,6.0,7.0]:
    v=qv*bv**2*dBv4/(2*mv*r0v); rh=mv*v/(qv*B0v)
    # simulate full circle, find min r
    def f(t,y):
        x,yy,vx,vy=y; return [vx,vy,qv/mv*vy*B0v,-qv/mv*vx*B0v]
    s=solve_ivp(f,(0,2*Th),[r0v,0,0,-v],rtol=1e-10,atol=1e-12,max_step=0.001)
    rmin=np.min(np.hypot(s.y[0],s.y[1]))
    safe= dBv4<r0v*(r0v-bv)*B0v/bv**2 or dBv4>r0v*(r0v+bv)*B0v/bv**2
    print('dB=',dBv4,' rmin=',round(rmin,4),' >b?',rmin>bv,' theory safe:',safe)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_D,_B,_E,_rh=sp.symbols('Delta B _E _rh',positive=True)   # 採点器は ΔB を Δ×B と読むので、同じ値になるように渡す
_d={dB:_D*_B}
_vals=[{q:1.3,m:.7,B0:.9,b:.45,r0:1.2,_D:1.4,_B:.8}, {q:.6,m:1.9,B0:2.3,b:.8,r0:1.1,_D:.7,_B:2.9}]
_Et=sp.solve(sp.Eq(2*sp.pi*r0*_E,sp.pi*b**2*dB),_E)[0]    # 誘導電場×時間（ファラデーの法則）
_v=q*_Et/m; _rho=sp.solve(sp.Eq(m*_v**2/_rh,q*_v*B0),_rh)[0]
check(__file__, [('1','v_0',_v.subs(_d)), ('2','PからQまでの時間',(sp.pi*_rho/_v).subs(_d)), ('3','変化量の大きさ',(-d3).subs(_d))], vals=_vals)
_c1=sp.solve(sp.Eq(r0-2*_rho,b),dB)[0]; _c2=sp.solve(sp.Eq(r0-2*_rho,-b),dB)[0]   # (4) 最も近づいた点が円柱の側面にのる ΔB
_tex=[('rho',_rho.subs(_d),b**2*_D*_B/(2*r0*B0)), ('R',(r0+2*_rho).subs(_d),r0+b**2*_D*_B/(r0*B0)),
      ('4 lower',_c1,r0*(r0-b)*B0/b**2), ('4 upper',_c2,r0*(r0+b)*B0/b**2)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
# 数値積分（電場をかける時間 1e-4 の分だけずれる）
_nr=lambda y,z: np.max(np.abs(np.array(y)-np.array(z)))<1e-3
_n={q:qv,m:mv,B0:B0v,b:bv,r0:r0v,dB:dBv}; _vn,_Rn,_Tn=[float(_x.subs(_n)) for _x in (_v,r0+2*_rho,sp.pi*_rho/_v)]
assert _nr(sim(qv,mv,B0v,bv,r0v,[(0,-dBv)],None,1e-3)[0][2:],[0,_vn])
assert _nr(sim(qv,mv,B0v,bv,r0v,[(0,-dBv)],None,_Tn+5e-5)[0],[_Rn,0,0,-_vn]) and _nr(y[2:],[0,0])
for _x in [.5,1.9,2.1,3.5,5.9,6.1,7.]:
    _v4=float(_v.subs({**_n,dB:_x}))
    _s=solve_ivp(lambda t,y: [y[2],y[3],qv/mv*y[3]*B0v,-qv/mv*y[2]*B0v],(0,2*Th),[r0v,0,0,-_v4],rtol=1e-10,atol=1e-12,max_step=.005)
    assert (np.min(np.hypot(_s.y[0],_s.y[1]))>bv)==(_x<float(_c1.subs(_n)) or _x>float(_c2.subs(_n)))
