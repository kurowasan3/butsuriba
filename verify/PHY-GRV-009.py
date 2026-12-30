# K20191-1: phasing rendezvous
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
th,nn,eps=sp.symbols('theta n epsilon',positive=True)
r=1-th/(2*sp.pi*nn)          # T1/T0
a1=r**sp.Rational(2,3)       # a/R
d=2*a1-1
V=sp.sqrt(2-1/a1)
print('V1/V0 alt form check', sp.simplify(V-sp.sqrt(2*d/(1+d))))
# n=1, theta=pi
for n_ in [1,2]:
    print('decel n=',n_,'d/R=',float(d.subs({th:sp.pi,nn:n_})),'V1/V0=',float(V.subs({th:sp.pi,nn:n_})))
# min n with d>=1/2
nmin=next(n_ for n_ in range(1,10) if float(d.subs({th:sp.pi,nn:n_}))>=0.5); print('nmin',nmin)
ra=1+sp.Rational(1,4); a2=ra**sp.Rational(2,3); V2=sp.sqrt(2-1/a2)
print('accel V/V0',float(V2),'apo',float(2*a2-1))
dv_dec=2*(1-float(V.subs({th:sp.pi,nn:2}))); dv_acc=2*(float(V2)-1)
print('total dV dec',dv_dec,'acc',dv_acc)
f=sp.sqrt(2-(1+eps)**sp.Rational(-2,3)); print('series',sp.series(f,eps,0,3))
# numerical orbit check: GM=1,R=1
def rhs(t,y): x,yv,vx,vy=y; rr=(x*x+yv*yv)**1.5; return [vx,vy,-x/rr,-yv/rr]
T0=2*np.pi
for Vfac,nrev,T1 in [(float(V.subs({th:sp.pi,nn:2})),2,0.75*T0),(float(V2),2,1.25*T0)]:
    s=solve_ivp(rhs,[0,nrev*T1],[1,0,0,Vfac],rtol=1e-11,atol=1e-12,dense_output=True)
    ts=np.linspace(0,nrev*T1,20001); rs=np.hypot(*s.sol(ts)[:2])
    end=s.y[:,-1]
    # station starts ahead by pi: angle pi + t (omega=1)
    ang=np.pi+nrev*T1; zx,zy=np.cos(ang),np.sin(ang)
    print('end pos',end[:2],'station',(zx,zy),'rmin',rs.min(),'rmax',rs.max())

# 登録した答えとの照合（軌道は運動方程式の数値積分だけで求め、ケプラーの法則・面積速度・エネルギー保存の式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
from functools import lru_cache
@lru_cache(None)
def _orb(gm,R_,v):                             # 点C (R,0) を接線方向に v で出る。(周期, 長軸の反対の端までの距離)。中心より下がる v は周期が短い
    f=lambda t,y:[y[2],y[3],-gm*y[0]/(y[0]**2+y[1]**2)**1.5,-gm*y[1]/(y[0]**2+y[1]**2)**1.5]
    ev=lambda t,y:y[1]; ev.terminal=True; ev.direction=-1                       # 反対側で軸を横切る＝半周
    s=solve_ivp(f,[0,200*R_/v],[R_,0,0,v],method='DOP853',events=ev,rtol=1e-12,atol=1e-14)
    x,y,a,b=s.y_events[0][0]; E=lambda x,y,a,b:(a*a+b*b)/2-gm/np.hypot(x,y)
    assert abs(E(x,y,a,b)/E(R_,0,0,v)-1)<1e-9 and abs((x*b-y*a)/(R_*v)-1)<1e-9 and abs(x*a+y*b)<1e-7*R_*v   # 保存則と、軸の端であること
    return 2*s.t_events[0][0],abs(x)
def _meet(gm,R_,t,n,lap=0):                    # n 周の時間に Z がちょうど C に来る（U が追いつく lap=0、Z が1周多く回る lap=1）
    v0=np.sqrt(gm/R_); T0_=_orb(gm,R_,v0)[0]    # 円運動の運動方程式 v²/R=GM/R² から
    F=lambda v:t+2*np.pi*n*_orb(gm,R_,v)[0]/T0_-2*np.pi*(n+lap)
    v=brentq(F,*((.45*v0,v0) if lap==0 else (v0,1.2*v0)),xtol=1e-13*v0); T,d=_orb(gm,R_,v)
    return T/T0_,d/R_,v/v0
_m=lambda i:(lambda s:_meet(s['G']*s['M'],s['R'],s['theta'],int(s['n']))[i])
_dec={n:_meet(1.,1.,np.pi,n) for n in range(1,7)}; _nm=min(n for n in _dec if _dec[n][1]>.5)                 # (3) n を総当たり
assert all((_dec[n][1]>.5)==(n>=2) for n in _dec)
_acc=_meet(1.,1.,np.pi,2,1); assert _acc[2]>1 and _acc[1]>1                                                  # (4) C が近地点なので衝突しない
_ve=lambda e:brentq(lambda v:_orb(1.,1.,v)[0]/_orb(1.,1.,1.)[0]-1-e,.8,1.2,xtol=1e-14)                       # (5) 周期が (1+ε) 倍になる速さ
_c=[((_ve(h)-_ve(-h))/2/h,(_ve(h)+_ve(-h)-2)/2/h**2) for h in (.02,.04)]; _c1,_c2=[(4*p-q)/3 for p,q in zip(*_c)]   # 1次・2次の係数（刻みの誤差を消す）
_sets=[dict(G=1.3,M=2.1,R=.87,theta=1.9,n=2,epsilon=.031),dict(G=.71,M=3.3,R=1.6,theta=4.7,n=3,epsilon=-.047)]
check(__file__, [('1','V_0',lambda s:brentq(lambda v:v*v/s['R']-s['G']*s['M']/s['R']**2,0,99,xtol=1e-13)),
                 ('1','T_0',lambda s:_orb(s['G']*s['M'],s['R'],np.sqrt(s['G']*s['M']/s['R']))[0]),
                 ('2','T_1/T_0',_m(0)),('2','d/R',_m(1)),('2','V_1/V_0',_m(2)),('3','n',_nm),('3','V_1/V_0',round(_dec[_nm][2],3)),
                 ("4","V_1'/V_0",round(_acc[2],2)),('5','V_1/V_0（ε の2次まで）',lambda s:1+_c1*s['epsilon']+_c2*s['epsilon']**2)], vals=_sets)
_dv3,_dv4=2*(1-_dec[_nm][2]),2*(_acc[2]-1); assert _dv4<_dv3 and _c2<0                                         # 加速の方が小さい
_tex=[('3 出会う時間/T0',_nm*_dec[_nm][0],1.50,2),('3 d/R (n=1)',_dec[1][1],.260,3),('3 d/R (n=2)',_dec[2][1],.651,3),("4 V1'/V0",_acc[2],1.067,3),('4 出会う時間/T0',2*_acc[0],2.50,2),
      ('4 遠地点/R',_acc[1],1.32,2),('4 (3) の和/V0',_dv3,.224,3),('4 (4) の和/V0',_dv4,.134,3)]
for _n,_p,_a,_k in _tex: assert round(_p,_k)==_a,(_n,_p,_a)
print('丸める前：V1/V0 =',_dec[_nm][2],_acc[2],' 係数 =',_c1,_c2,[(t[0],float(t[1])) for t in _tex])
print('PHY-GRV-009：記述の数値',len(_tex),'個と一致')
