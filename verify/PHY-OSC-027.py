# K20081-1: べき乗の中心力による円運動に小さな一定の抵抗力がはたらくとき
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
k,r,m,D,n=sp.symbols('k r m D n',real=True)
K=k*r**(n+1)/2            # from m v^2/r = k r^n
dVdr=k*r**n               # attractive: dV/dr = F
dKdr=sp.diff(K,r); dEdr=dKdr+dVdr
ratio=sp.simplify(dKdr/dEdr); print('dK/dE =',ratio)
# speed change rate: m v dv/dt = ratio * (-D v)
print('dv/dt =',sp.simplify(-ratio*D/m))
# numeric
def sim(nn,kk=1.0,mm=1.0,DD=1e-3,r0=1.0,tend=None):
    v0=np.sqrt(kk*r0**(nn+1)/mm)
    def rhs(t,y):
        x,yv,vx,vy=y; rr=np.hypot(x,yv); sp_=np.hypot(vx,vy)
        F=kk*rr**nn
        return [vx,vy,-F*x/rr/mm-DD*vx/sp_/mm,-F*yv/rr/mm-DD*vy/sp_/mm]
    s=solve_ivp(rhs,[0,tend],[r0,0,0,v0],rtol=1e-10,atol=1e-12,dense_output=True,max_step=0.05)
    return s,v0
for nn in [1.0,-2.0,-1.0,-1.5,0.0]:
    tend=60.0
    s,v0=sim(nn,tend=tend)
    ts=np.linspace(0,tend,6001); Y=s.sol(ts); spd=np.hypot(Y[2],Y[3]); rr=np.hypot(Y[0],Y[1])
    slope=np.polyfit(ts,spd,1)[0]
    th=-(nn+1)/(nn+3)*1e-3
    print('n=%5.1f  numeric dv/dt=%.4e  theory=%.4e   r: %.4f -> %.4f'%(nn,slope,th,rr[0],rr[-1]))
# n=-1: r(t)=r0 exp(-D t/(m v)), v=sqrt(k/m)
s,v0=sim(-1.0,tend=200.0); ts=np.linspace(0,200,5); Y=s.sol(ts); rr=np.hypot(Y[0],Y[1])
print('n=-1 r num',rr,' th',np.exp(-1e-3*ts/(1.0*v0)))
# gravity: v grows D/m; r=GM/v^2 ; time for r -> r0/4 is m v0/D
s,v0=sim(-2.0,tend=1000.0); ts=np.array([0,500,1000.]); Y=s.sol(ts)
print('n=-2 speed num',np.hypot(Y[2],Y[3]),' th',v0+1e-3*ts)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_v,_dv,_v0,_q,_la,_ep,_t,_r0=sp.symbols('_v _dv v_0 _q _la _ep _t _r0',positive=True)
_cir=lambda F: sp.sqrt(F*r/m)                                # 円運動 m v^2/r = F の速さ
_vc=_cir(k*r**n); _K=m*_vc**2/2; _U=k*r**(n+1)/(n+1)
_ra=sp.simplify(sp.diff(_K,r)/(sp.diff(_K,r)+k*r**n))        # ΔE = ΔK + FΔr
_acc=sp.solve(sp.Eq(m*_v*_dv,_ra*(-D*_v)),_dv)[0]            # ΔK = mvΔv, ΔE = -DvΔt
_f=sp.simplify((_vc.subs(r,r/4)/_vc).subs(n,-2).subs({k:1.7,r:.9,m:.6}))      # 半径が 1/4 になると速さは何倍か
_tm=(_f-1)*_v0/_acc.subs(n,-2)
_vals=[{k:1.7,r:.83,m:.6,D:.021,n:.7,_v0:1.9,_q:.4,_la:1.3,_ep:.27,_t:2.1,_r0:.9}, {k:.45,r:1.9,m:1.4,D:.053,n:-1.8,_v0:.7,_q:1.6,_la:.35,_ep:.62,_t:5.3,_r0:1.7}]
for _s in _vals: assert _ok(sp.diff(_U,r).subs(_s),(k*r**n).subs(_s))
check(__file__, [('1','v',_vc), ('1','K',_K), ('1','K/U',_K/_U), ('2','ΔK/ΔE',_ra), ('2','Δv/Δt',_acc), ('3','時間',_tm)], vals=_vals)
for _n in (-2.99,-2,-1.01,-.99,0,3): assert (_acc.subs({n:_n,D:1,m:1})>0)==(-3<_n<-1), '3 範囲'
_F=_q*_la/(2*sp.pi*_ep*r); _v4=_cir(_F)                      # (4) 直線電荷
for _s in _vals: assert _ok(_v4.subs(r,.3).subs(_s),_v4.subs(r,2.9).subs(_s))      # 半径によらない
_a=D*_v4/(_F*r)                                              # 速さ一定なので F Δr = -DvΔt、Δr/Δt = -a r
_tex=[('4 v',_v4,sp.sqrt(_q*_la/(2*sp.pi*_ep*m))), ('4 r(t)',_r0*sp.exp(-_a*_t),_r0*sp.exp(-D*_t/m*sp.sqrt(2*sp.pi*_ep*m/(_q*_la))))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
# 数値積分（D が有限なので、ずれは D の程度）
assert all(_ok(_x,_y,5e-3) for _x,_y in zip(rr,[float(sp.exp(-_a*_t).subs({_q:2*sp.pi,_la:1,_ep:1,m:1,D:1e-3,_t:_z})) for _z in np.linspace(0,200,5)]))
_sp=np.hypot(Y[2],Y[3]); assert _ok(_sp[-1],2,5e-3) and _ok(1000,_tm.subs({m:1,_v0:1,D:1e-3}))      # n=-2：m v0/D で速さ2倍
assert _ok(np.hypot(Y[0],Y[1])[-1],.25,1e-2)                 # そのとき半径 1/4
for _n in (1.0,-1.5):
    _so,_=sim(_n,tend=60.0); _z=np.linspace(0,60,6001); _Y=_so.sol(_z)
    assert _ok(np.polyfit(_z,np.hypot(_Y[2],_Y[3]),1)[0],_acc.subs({n:_n,D:1e-3,m:1}),5e-3)
