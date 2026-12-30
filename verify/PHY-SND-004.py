# M70-1: pulse sonar on P (speed u) toward Q (speed v toward P, then stops). Echo intervals.
import sympy as sp, numpy as np
V,u,v,tau,l0,t0=sp.symbols('V u v tau l0 t0',positive=True)
def echo_time(te, xP0, xQ0, uu, vv, VV):
    # P at xP0+uu t (moving +x), Q at xQ0-vv t (moving -x). pulse emitted at te from P
    t=sp.symbols('t')
    xe=xP0+uu*te
    th=sp.solve(sp.Eq(xe+VV*(t-te), xQ0-vv*t),t)[0]       # hits Q
    xh=xQ0-vv*th
    tb=sp.solve(sp.Eq(xh-VV*(t-th), xP0+uu*t),t)[0]       # back to P
    return sp.simplify(th), sp.simplify(tb)
th0,tb0=echo_time(0,0,l0,u,v,V)
print("t0 (round trip) =",sp.factor(tb0))
th1,tb1=echo_time(tau,0,l0,u,v,V)
r1=sp.factor(sp.simplify((tb1-tb0)/tau)); print("tau1/tau =",r1)
_,tb0s=echo_time(0,0,l0,u,0,V); _,tb1s=echo_time(tau,0,l0,u,0,V)
r2=sp.factor(sp.simplify((tb1s-tb0s)/tau)); print("tau2/tau =",r2)
print("distance at echo return:",sp.factor(sp.simplify(l0-(u+v)*tb0)))
# solve inverse with numbers
Vn=340; un=20; vn=10; taun=0.100
r1n=float(r1.subs({V:Vn,u:un,v:vn})); r2n=float(r2.subs({V:Vn,u:un}))
print("tau1,tau2:",r1n*taun,r2n*taun)
t1m,t2m=round(r1n*taun,4),round(r2n*taun,4); print("given (rounded 3 sig):",t1m,t2m)
R1,R2=t1m/taun,t2m/taun
uu=Vn*(1-R2)/(1+R2); q=R1/R2; vv=Vn*(1-q)/(1+q); print("recovered u,v",uu,vv)
# exact recovery from exact ratios
print("exact recover", Vn*(1-r2n)/(1+r2n), Vn*(1-r1n/r2n)/(1+r1n/r2n))
t0n=0.500
L0=t0n*(Vn+un)*(Vn+vn)/(2*Vn); print("l0",L0,"at return",L0-(un+vn)*t0n, t0n*(Vn-un)*(Vn-vn)/(2*Vn))
# frequency analogue: fB/f0 = 1/r1
print("fB/f0", sp.simplify(1/r1))

# 登録した答えとの照合（P・Q・パルスの位置を時刻の関数にして、出会う時刻を数値で求める）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq, fsolve
def _back(te,l,V_,u_,v_,ts=np.inf):            # te に出たパルスが P に戻る時刻。t=0 の距離 l。Q は ts で急停止
    P=lambda t:u_*t; Q=lambda t:l-v_*min(t,ts); far=te+9*l/(V_-u_)
    th=brentq(lambda t:P(te)+V_*(t-te)-Q(t),te,far,xtol=1e-14,rtol=1e-14)       # Q に当たる時刻
    return brentq(lambda t:Q(th)-V_*(t-th)-P(t),th,th+far,xtol=1e-14,rtol=1e-14)
_gap=lambda V_,u_,v_,T,ts=np.inf,te=0.,l=None: (lambda L:_back(te+T,L,V_,u_,v_,ts)-_back(te,L,V_,u_,v_,ts))(l or 50*V_*T)   # 続く2つが戻る間隔
_late=lambda V_,u_,v_,T: _gap(V_,u_,v_,T,ts=2*T,te=9*T)                         # Q が止まった後に出した2つ
_uv=fsolve(lambda z:[_gap(340.,z[0],z[1],.1)/.0838-1,_late(340.,z[0],z[1],.1)/.0889-1],[30.,30.],xtol=1e-10)   # (4)
_l=[brentq(lambda l:_back(0,l,340.,a,b)-.5,20,300) for a,b in (_uv,(20.,10.))]  # (5) (4) の丸める前と丸めた値の両方
_l2=[l-(a+b)*.5 for l,(a,b) in zip(_l,(_uv,(20.,10.)))]                         # 受信した瞬間（.5 s 後）の Q と P の位置の差
_r2=lambda x: float(f'{x:.1e}')                # 有効数字2桁に丸める
assert _r2(_l[0])==_r2(_l[1]) and _r2(_l2[0])==_r2(_l2[1])                      # 途中の丸めで答えの桁は変わらない
_sets=[dict(V=2.9,u=.31,v=.47,l=3.7,tau=.053),dict(V=1.6,u=.43,v=.22,l=2.3,tau=.029)]
check(__file__, [('1','t_0',lambda s:_back(0,s['l'],s['V'],s['u'],s['v'])),('2','τ_1',lambda s:_gap(s['V'],s['u'],s['v'],s['tau'])),
                 ('3','τ_2',lambda s:_late(s['V'],s['u'],s['v'],s['tau'])),('4','u',_r2(_uv[0])),('4','v',_r2(_uv[1])),
                 ('5','発した瞬間の距離',_r2(_l[1])),('5','受信した瞬間の距離',_r2(_l2[1]))], vals=_sets, tol=1e-6)
_tex=[]
for _s in _sets:                               # (6) 山を周期 1/f0 で出し、戻る間隔の逆数を振動数とする
    _V,_u,_v,_f=_s['V'],_s['u'],_s['v'],1/_s['tau']
    _tex.append(('6 f_B',1/_gap(_V,_u,_v,1/_f),(_V+_u)*(_V+_v)/((_V-_u)*(_V-_v))*_f,1e-6))
for _n,_p,_a,_e in _tex: assert abs(_p-_a)<=_e*abs(_a),(_n,_p,_a)
print('丸める前 u,v =',_uv,' 発した瞬間・受信した瞬間 =',_l,_l2,'（それぞれ u,v が丸める前／20,10）')
print('PHY-SND-004：記述の式',len(_tex),'個と一致')
