# T20131-1 : 向かい合うばね振り子2個の弾性衝突の繰り返し（重心座標と相対座標）
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
w=1.0; d=1.0
def simulate(u,tmax,ncol=8):
    # x1,x2: 各小球の自然長位置からの変位（右向き正）. 接触: x1-x2=d
    t0=0.0; s=np.array([0,0,u,0.0]); cols=[]
    while t0<tmax and len(cols)<ncol:
        ev=lambda t,s:(s[0]-s[1])-d; ev.terminal=True; ev.direction=1
        sol=solve_ivp(lambda t,s:[s[2],s[3],-w**2*s[0],-w**2*s[1]],[t0,tmax],s,events=ev,rtol=1e-12,atol=1e-12,max_step=0.01)
        if sol.status!=1: break
        t0=sol.t_events[0][0]; s=sol.y_events[0][0].copy()
        cols.append((t0,s[0],s[1],s[2],s[3]))
        s[2],s[3]=s[3],s[2]      # 等質量の弾性衝突＝速度の交換
        s[0]-=1e-12
    return cols,s,t0
for u in [1.2,2/np.sqrt(3),1.6,3.0]:
    cols,_,_=simulate(u,200)
    ts=[c[0] for c in cols]; dts=np.diff(ts)
    s_=u/w; phi=np.arccos(d/s_)
    print('u=%.4f t1 num %.6f th %.6f | intervals'%(u,ts[0],np.arcsin(d/s_)/w),np.round(dts,6),' th',round(2*(np.pi-phi)/w,6))
u=2/np.sqrt(3)
cols,_,_=simulate(u,200,ncol=8)
for k,c in enumerate(cols[:7]):
    print('collision',k+1,'t=%.5f x1=%.5f x2=%.5f v1=%.5f v2=%.5f'%c)
# 状態の周期性: t=10π で初期状態 (0,0,u,0) に戻るか
cols,s,t0=simulate(u,10*np.pi-1e-9,ncol=100)
sol=solve_ivp(lambda t,s:[s[2],s[3],-s[0],-s[1]],[t0,10*np.pi],s,rtol=1e-12,atol=1e-12)
print('state at 10pi:',np.round(sol.y[:,-1],6),' #collisions',len(cols))
# より短い時間で戻らないこと: 2π,4π,...,8π と 5π/3 の倍数を確認
for T in [2*np.pi,4*np.pi,5*np.pi/3*3, 6*np.pi,8*np.pi]:
    cols,s,t0=simulate(u,T-1e-9,ncol=100)
    sol=solve_ivp(lambda t,s:[s[2],s[3],-s[0],-s[1]],[t0,T],s,rtol=1e-12,atol=1e-12)
    print('T=%.4f state'%T,np.round(sol.y[:,-1],4))
# 記号的: 2回目の衝突位置 x1=d cos2φ, cosφ=d/s
s_,dd=sp.symbols('s d',positive=True)
phi=sp.acos(dd/s_)
print('x1 at 2nd:',sp.simplify(dd*sp.cos(2*phi)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_u,_w,_d,_k,_m,_t=sp.symbols('u omega d k m _t',positive=True); _a,_b,_p,_q=sp.symbols('_a _b _p _q',real=True)
_vals=[{_d:.37,_k:23.0,_m:.61,_u:5.1}, {_d:1.3,_k:3.7,_m:1.9,_u:2.2}]
for _s in _vals: _s[_w]=(_s[_k]/_s[_m])**.5; assert _s[_u]>_s[_w]*_s[_d]
_umin=sp.solve(sp.Eq(_u/_w,_d),_u)[0]                        # 小球1だけの単振動 (u/ω)sinωt の振幅が d
_t1=sp.asin(sp.solve(sp.Eq(_u/_w*_p,_d),_p)[0])/_w           # sinωt1
_v=sp.diff(_u/_w*sp.sin(_w*_t),_t).subs(_t,_t1)              # 衝突直前の小球1の速度
_hit=lambda p,q: [_z for _z in sp.solve([sp.Eq(_a+_b,p+q),sp.Eq(_a**2+_b**2,p**2+q**2)],[_a,_b]) if sp.simplify(_z[0]-p)!=0][0]
_v1,_v2=_hit(_v,sp.Integer(0))
_g1,_g2=_hit(_p,_q); assert sp.simplify(_g1+_g2-_p-_q)==0 and sp.simplify((_g1-_g2)+(_p-_q))==0      # (3) Y' は不変、D' は符号だけ反転
# (4) 衝突直後 D=d, D'=-V：D=d cosωt-(V/ω)sinωt が次に d になるのは tan(ωt/2)=-V/(ωd)
_dt=2*(sp.pi-sp.atan((_v1-_v2)*-1/(_w*_d)))/_w
# (5) Y=(u/2ω)sinωt は衝突で変わらず、衝突のとき D=d
_u5=2*_w*_d/sp.sqrt(3); _Y=_u/(2*_w)*sp.sin(_w*_t)
_xx=[]
for _n in (1,2):
    _yn=_Y.subs(_t,_t1+_n*_dt).subs(_u,_u5); _xx.append((_yn+_d/2,_yn-_d/2))
# (6) Y は 2π/ω、D は Δt ごとに同じ状態：両方の整数倍になる最小の時間
_rt=sp.nsimplify(sp.simplify((_dt*_w/(2*sp.pi)).subs(_u,_u5))); assert _rt.is_Rational
_Tq=_rt.p*2*sp.pi/sp.sqrt(_k/_m); _N=_rt.q                   # _rt.p 周期 = _rt.q 回の衝突
check(__file__, [('2','小球1の速度',_v1), ('4','Δt',_dt), ('5','2回目の x_1',_xx[0][0]), ('5','2回目の x_2',_xx[0][1]), ('5','3回目の x_1',_xx[1][0]), ('5','3回目の x_2',_xx[1][1]),
                 ('6','時間',_Tq), ('6','衝突の回数',_N)], vals=_vals)
_tex=[('1 u の下限',_umin,_w*_d), ('1 t1',_t1,sp.asin(_w*_d/_u)/_w), ('2 小球2の速度',_v2,sp.sqrt(_u**2-_w**2*_d**2))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
# 数値積分（ω=1, d=1）：衝突を順に追う
_z={_w:1,_d:1,_k:1,_m:1}
for _un in (1.2,1.6,3.0):
    _c=simulate(_un,60,ncol=6)[0]; _n={**_z,_u:_un}
    assert _ok(_c[0][0],_t1.subs(_n)) and _ok(_c[0][3],_v2.subs(_n)) and abs(_c[0][4])<1e-8 and all(_ok(_q,_dt.subs(_n)) for _q in np.diff([_e[0] for _e in _c]))
assert len(simulate(.98,60)[0])==0                           # u<ωd では衝突しない
_Tn=float(_Tq.subs(_z)); _c,_s,_t0=simulate(u,_Tn-1e-9,ncol=100); assert len(_c)==_N
for _i in (0,1):
    for _j in (0,1): assert abs(_c[_i+1][_j+1]-float(_xx[_i][_j].subs(_z)))<1e-6
_back=lambda T,s,t0: solve_ivp(lambda t,s:[s[2],s[3],-s[0],-s[1]],[t0,T],s,rtol=1e-12,atol=1e-12).y[:,-1]-np.array([0,0,u,0])
assert abs(_back(_Tn,_s,_t0)).max()<1e-6
for _i in range(1,int(_rt.p)):                               # それより短い 2π/ω の整数倍では戻らない
    _c,_s,_t0=simulate(u,2*np.pi*_i-1e-9,ncol=100); assert abs(_back(2*np.pi*_i,_s,_t0)).max()>.1
