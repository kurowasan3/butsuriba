# O20171-1 train between stations: accel force F, braking force 2F, speed limit Vm
import sympy as sp, numpy as np
F,L,Vm,M,mu,v=sp.symbols('F L V_m M mu v',positive=True)
a=F/M; b=2*F/M
# (1) max mass to reach Vm
M0=sp.solve(sp.Eq(Vm**2/(2*a)+Vm**2/(2*b),L),M)[0]; print("M0=",M0)
# (2) time at M0 (triangle)
T0=sp.simplify((Vm/a+Vm/b).subs(M,M0)); print("T0=",T0)
# (3) T(v) for mass M
T=L/v + v/2*(1/a+1/b); print("T(v)=",sp.simplify(T))
Tm=T.subs(M,mu*M0)
x=sp.symbols('x',positive=True)
sols=sp.solve(sp.Eq(Tm.subs(v,x*Vm),T0),x); print("roots x=",[sp.simplify(s) for s in sols])
print("check 1/(1+sqrt(1-mu)) :",[sp.simplify(s-1/(1+sp.sqrt(1-mu))) for s in sols])
# reachable speed for mass mu*M0
vreach=sp.sqrt(sp.solve(sp.Eq(v**2/(2*a)+v**2/(2*b),L).subs(M,mu*M0),v**2)[0]) if False else sp.sqrt(2*L/((1/a+1/b).subs(M,mu*M0)))
print("vreach/Vm=",sp.simplify(vreach/Vm))
for m in [0.2,0.5,0.8,0.99]:
    big=1/(1-np.sqrt(1-m)); small=1/(1+np.sqrt(1-m)); print(m,small,big,1/np.sqrt(m))
# minimal T(v) location
vstar=sp.solve(sp.diff(T,v),v); print("argmin T:",vstar," reach:",sp.sqrt(2*L/(1/a+1/b)))
# (4) energy ratio mu*x^2
xs=1/(1+sp.sqrt(1-mu)); print("E/E0=",sp.simplify(mu*xs**2), " mu=3/4:",sp.nsimplify((mu*xs**2).subs(mu,sp.Rational(3,4))))
print("x(mu=3/4)=",xs.subs(mu,sp.Rational(3,4)))
# (5) shortest time for mass mu*M0 with limit Vm
Tmin=sp.simplify(Tm.subs(v,Vm)); print("Tmin(mu)=",Tmin)
# numeric simulation of trajectory for mu=3/4
import scipy.integrate as si
Fv,Lv,Vmv=1.0,1.0,1.0
M0v=float(M0.subs({F:Fv,L:Lv,Vm:Vmv})); Mv=0.75*M0v; vc=float(xs.subs(mu,0.75))*Vmv
av,bv=Fv/Mv,2*Fv/Mv
# simulate: accel to vc, cruise, brake to stop at L
dt=1e-5; t=0; xpos=0; vel=0; phase=0
while True:
    stop_dist=vel**2/(2*bv)
    if phase==0:
        vel+=av*dt
        if vel>=vc: vel=vc; phase=1
    elif phase==1:
        if xpos+stop_dist>=Lv: phase=2
    if phase==2:
        vel-=bv*dt
        if vel<=0: break
    xpos+=vel*dt; t+=dt
print("sim time",t," T0=",float(T0.subs({L:Lv,Vm:Vmv}))," final x",xpos)

# 登録した答えとの照合（力から加速・減速の区間を数値積分して、時間・距離・仕事を求める。上の T(v) や答えの式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
def _ph(f_,m_,p,q):                            # 力 f_ で速さ p から q まで：(時間, 距離, 力の仕事)
    e=lambda t,y:y[1]-q; e.terminal=True
    s=solve_ivp(lambda t,y:[y[1],f_/m_,f_*y[1]],[0,1e6],[0.,p,0.],events=e,rtol=1e-11,atol=1e-13); return s.t[-1],s.y[0,-1],s.y[2,-1]
def _run(s,m_,u):                              # 設定速度 u：(所要時間, 巡航区間の長さ, 駆動力の仕事)。巡航区間が負でも形式的に計算する
    ta,xa,W=_ph(s['F'],m_,0.,u); tb,xb,_=_ph(-2*s['F'],m_,u,0.); c=s['L']-xa-xb; return ta+tb+c/u,c,W
_sets=[dict(F=1.7,L=5.3,V_m=2.3,M=.61,v=1.9,mu=.37),dict(F=3.1,L=2.9,V_m=1.4,M=2.7,v=.83,mu=.82)]
_M0=lambda s:brentq(lambda m_:_run(s,m_,s['V_m'])[1],1e-3,1e3,xtol=1e-13)          # 巡航区間が 0 になる質量
_T0=lambda s:_run(s,_M0(s),s['V_m'])[0]
def _roots(s,k):                               # 所要時間が T0 になる設定速度を、形式的な範囲まで走査して全部探す。到達できる最大の速度も返す
    m_,T_=k*_M0(s),_T0(s); f=lambda x:_run(s,m_,x*s['V_m'])[0]-T_; xs=np.geomspace(.05,60,120); y=[f(x) for x in xs]
    r=[brentq(f,p,q,xtol=1e-12)*s['V_m'] for p,q,u,w in zip(xs,xs[1:],y,y[1:]) if u*w<0]
    return r,brentq(lambda u:_run(s,m_,u)[1],1e-2*s['V_m'],60*s['V_m'],xtol=1e-12),m_
def _v4(s,k=None):                             # 巡航区間が負でなく、制限速度も守る解だけ
    r,_,m_=_roots(s,k or s['mu']); ok=[u for u in r if _run(s,m_,u)[1]>=0 and u<=s['V_m']]; assert len(r)==2 and len(ok)==1,(r,ok); return ok[0]
def _fast(s):                                  # μ=3/4、制限速度と到達できる速度の範囲を走査した最短時間
    r,top,m_=_roots(s,.75); us=np.linspace(.02,1,197)*min(top,s['V_m']); T_=[_run(s,m_,u)[0] for u in us]; assert np.argmin(T_)==len(us)-1; return T_[-1]
_W=lambda s:_run(s,.75*_M0(s),_v4(s,.75))[2]/_run(s,_M0(s),s['V_m'])[2]
check(__file__, [('1','M_0',_M0),('2','T_0',_T0),('3','T(v)',lambda s:_run(s,s['M'],s['v'])[0]),('4','v',_v4),
                 ('5','設定速度は V_m の何倍か',lambda s:_v4(s,.75)/s['V_m']),('5','仕事は何倍か',_W),('5','最短の所要時間',_fast)], vals=_sets)
_tex=[]                                        # 記述の式：名前、計算、答え
for _s in _sets:
    _h=1e-4*_s['v']; _l=_s['L']-3*_s['M']*_s['v']**2/(4*_s['F']); _T=lambda u:_run(_s,_s['M'],u)[0]
    _r,_u,_m=_roots(_s,_s['mu'])
    _tex+=[('3 巡航区間の長さ',_run(_s,_s['M'],_s['v'])[1],_l),('3 dT/dv',(_T(_s['v']+_h)-_T(_s['v']-_h))/2/_h,-_l/_s['v']**2),
           ('4 もう1つの解',_r[1],_s['V_m']/(1-np.sqrt(1-_s['mu']))),('4 到達できる最大の設定速度',_u,_s['V_m']/np.sqrt(_s['mu']))]
    assert _l>0 and _r[1]>_u>_s['V_m']>_r[0] and _run(_s,_m,_r[1])[1]<0                # もう1つの解は到達できる最大の速度を超え、巡航区間が負
    _g=np.linspace(.5,1.5,101)*_u; assert np.argmin([_run(_s,_m,u)[0] for u in _g])==50      # (3) 形式的な最小は、巡航区間が 0 になる速度
for _n,_c,_a in _tex: assert abs(_c-_a)<=1e-6*abs(_a),(_n,_c,_a)
print('PHY-KIN-011：記述の式',len(_tex),'個と一致')
