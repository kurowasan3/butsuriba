# N65-1: Coulomb barrier, CM energy, thermal mean relative KE, 2->1 impossibility
import sympy as sp, numpy as np
k0,e,R,kB=9.0e9,1.6e-19,4.0e-15,1.4e-23
U=k0*e**2/R; MeV=1.6e-13; print('U=',U,'J =',U/MeV,'MeV')
# head-on: projectile m1 on target m2 at rest; closest approach when common velocity
m1,m2,v,Uc=sp.symbols('m1 m2 v U',positive=True)
V=m1*v/(m1+m2); lost=sp.simplify(m1*v**2/2-(m1+m2)*V**2/2)
Kmin=sp.solve(sp.Eq(lost,Uc),v)[0]; Kp=sp.simplify(m1*Kmin**2/2); print('K_min=',Kp)
m=1
print('d on t:',U/MeV*5/3,' t on d:',U/MeV*5/2)
# numeric check by integrating Coulomb repulsion of point charges (d on t), K slightly above/below
from scipy.integrate import solve_ivp
mu=1.66e-27
def run(K,ma,mb):
    va=np.sqrt(2*K/ma)
    def f(t,y):
        xa,xb,ua,ub=y; F=k0*e**2/(xb-xa)**2
        return [ua,ub,-F/ma,F/mb]
    ev=lambda t,y:(y[1]-y[0])-R; ev.terminal=True
    turn=lambda t,y:(y[3]-y[2]); turn.terminal=True
    s=solve_ivp(f,[0,1e-18],[0,2e-12,va,0],events=[ev,turn],rtol=1e-10,atol=1e-22,max_step=1e-22)
    return 'touch' if len(s.t_events[0]) else 'turn'
for K in [U*5/3*0.99,U*5/3*1.01]:
    print('d on t, K/U=',K/U,run(K,2*mu,3*mu))
for K in [U*5/2*0.99,U*5/2*1.01]:
    print('t on d, K/U=',K/U,run(K,3*mu,2*mu))
# thermal: mean of mu*vrel^2/2 = 3/2 kT (Monte Carlo)
rng=np.random.default_rng(0); T=1.0; ma,mb=2.0,3.0
v1=rng.normal(0,np.sqrt(T/ma),(400000,3)); v2=rng.normal(0,np.sqrt(T/mb),(400000,3))
muu=ma*mb/(ma+mb); print('MC mean rel KE /(1.5kT)=',np.mean(0.5*muu*np.sum((v1-v2)**2,1))/1.5)
Tn=2*U/(3*kB); print('T needed',Tn,' naive',U/(3*kB))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_m,_k,_T,_a1,_a2=sp.symbols('m k_B T a1 a2',positive=True)
_sig=lambda x,n: float(f'{float(x):.{n-1}e}')
_Kd,_Kt=Kp.subs({m1:2,m2:3}),Kp.subs({m1:3,m2:2})                    # 最接近で速度が等しくなる条件から
_rel=sp.expand(2*_m*_a1**2/2+3*_m*_a2**2/2-5*_m*((2*_a1+3*_a2)/5)**2/2)  # 全体－重心の運動エネルギー
_mu=sp.simplify(2*_rel/(_a1-_a2)**2); assert not _mu.has(_a1,_a2)
_v2=lambda M_: 3*_k*_T/M_                                             # <v²>。向きが無関係なので <v1・v2>=0
_mean=sp.simplify(_mu*(_v2(2*_m)+_v2(3*_m))/2); _cm=sp.simplify(5*_m*(4*_v2(2*_m)+9*_v2(3*_m))/25/2)
_T1=sp.solve(sp.Eq(_mean,Uc),_T)[0]; _T2=sp.solve(sp.Eq(3*_k*_T/2,Uc/2),_T)[0]
_T1v=float(_T1.subs({Uc:U,_k:kB}))
check(__file__, [('1','K_d',_Kd), ('1','K_t',_Kt), ('2','μ',_mu), ('3','平均値',_mean), ('3','T_1',_sig(_T1v,2)), ('4','T_2/T_1',_T2/_T1)],
      vals=[{Uc:1.7,_m:.83,_k:1.3,_T:2.9}, {Uc:.46,_m:2.1,_k:.71,_T:5.3}])
_tex=[('3 T1 の式',_T1,2*Uc/(3*_k)), ('4 重心の運動',_cm,3*_k*_T/2)]     # 名前、計算、答え
for _n,_c,_a in _tex:
    for _s in ({Uc:1.7,_k:1.3,_T:2.9},{Uc:.46,_k:.71,_T:5.3}): assert abs(float((_c/_a).subs(_s))-1)<1e-9, _n
# 数値積分（出発点 2e-12 m の位置エネルギー R/2e-12 の分だけ補正して ±0.5 %）と、速度分布のモンテカルロ
_h=1-R/2e-12
for _K,_ma,_mb in ((_Kd,2,3),(_Kt,3,2)):
    _K=float(_K.subs(Uc,U))*_h; assert (run(_K*.995,_ma*mu,_mb*mu),run(_K*1.005,_ma*mu,_mb*mu))==('turn','touch')
assert abs(np.mean(0.5*muu*np.sum((v1-v2)**2,1))/1.5-1)<.01
# (5) 運動量保存で X の速度を決めると、反応後の運動エネルギーは必ず反応前以下。発熱（静止エネルギーの減少 q>0）と両立しない
_g=np.random.default_rng(2); _w1,_w2=_g.normal(size=(2,2000,3)); _wX=(2*_w1+3*_w2)/5
assert np.all((2*_w1**2+3*_w2**2-5*_wX**2).sum(1)/2>0)
print('PHY-NUC-006：答えの式',len(_tex),'個と一致','  T1 =',_T1v)
