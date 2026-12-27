# J034-1: Coulomb-friction spring oscillator, inverse determination
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,k,g,X0,xf,T=0.50,50.0,9.8,0.140,0.020,0.94
half=np.pi*np.sqrt(m/k); n=T/half; print('half period',half,' T/half',n)
n=3
d=(X0-xf)/(2*n); mup=k*d/(m*g); print('d',d,"mu'",mup)
mu_lo=k*xf/(m*g); mu_hi=k*(X0-4*d)/(m*g); print('mu range',mu_lo,mu_hi)
# path and heat
turns=[X0-2*j*d for j in range(n+1)]; L=sum(turns[j]+turns[j+1] for j in range(n)); print('turns',turns,'L',L)
print('heat',mup*m*g*L,' energy diff',0.5*k*(X0**2-xf**2))
# simulate with mu chosen in range, e.g. 0.4
def simulate(mu,mup,X0):
    x,v,t=X0,0.0,0.0; hist=[]
    while True:
        if abs(k*x)<=mu*m*g and v==0.0: return x,t,hist
        s=-np.sign(k*x) # direction of motion starting from rest
        def f(tt,y): return [y[1], (-k*y[0]-mup*m*g*s)/m]
        ev=lambda tt,y:y[1]; ev.terminal=True; ev.direction=-s
        sol=solve_ivp(f,[t,t+10],[x,1e-12*s],events=ev,rtol=1e-11,atol=1e-13,max_step=1e-3)
        x=sol.y_events[0][0][0]; t=sol.t_events[0][0]; v=0.0; hist.append((round(t,4),round(x,5)))
for mu in [0.21,0.4,0.6]:
    print('mu',mu,simulate(mu,mup,X0))
# (5) without timing: possible mu' = 3kX0/(7 n m g) for odd n, check n=1,5 by simulation with mu = mu' (min allowed)
for nn in [1,3,5,7]:
    dd=3*X0/(7*nn); mm=k*dd/(m*g); xf_,t_,h=simulate(max(mm,k*xf/(m*g))*1.0000001,mm,X0)
    print(nn,'mu_p',mm,'final',xf_,'t/half',t_/half)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_r2=lambda z: float(f'{float(z):.2g}')                       # 有効数字2桁（答えの桁）に丸めてから比べる
_mu,_m,_g,_k,_x=sp.symbols("mu' m g k x",positive=True)
_d=sp.solve(sp.Eq(-_k*_x+_mu*_m*_g,0),_x)[0]                  # 左向きに動く間のつり合いの位置
_n=round(T/half); assert abs(T/half-_n)<.02
_tn=lambda dd,N: [X0]+[(-1)**j*(X0-2*j*dd) for j in range(1,N+1)]      # 折り返し点（中心 ±d について対称に移る）
_dn=float(sp.solve(sp.Eq(-(X0-2*_n*_x),-xf),_x)[0]); _mn=float(sp.solve(sp.Eq(_d.subs({_m:m,_g:g,_k:k}),_dn),_mu)[0])
_tp=_tn(_dn,_n); _Ln=sum(abs(p-q) for p,q in zip(_tp,_tp[1:]))
_vals=[{_mu:.23,_m:.6,_g:9.8,_k:41}, {_mu:.47,_m:1.7,_g:9.8,_k:23}]
check(__file__, [('1','d',_d), ('2','時間',_r2(half)), ('2','区間の数',_n), ('2',"μ'",_r2(_mn)), ('4','L',_r2(_Ln))], vals=_vals)
_lo,_hi=k*abs(_tp[3])/(m*g),min(k*abs(_tp[j])/(m*g) for j in (1,2))    # 3回目で止まり、1・2回目では止まらない
for _nm,_c,_f in [('3 下限',_lo,.20), ('3 上限',_hi,.61), ('4 熱',_mn*m*g*_Ln,.48), ('4 弾性エネルギーの減少',k*(X0**2-xf**2)/2,.48)]: assert _ok(_r2(_c),_f), _nm
assert _ok(_mn*m*g*_Ln,k*(X0**2-xf**2)/2) and _lo>=_mn-1e-12
for _q in (_lo*1.001,(_lo+_hi)/2,_hi*.999):                   # 数値積分：範囲の中では 3 区間、0.94 s、-0.020 m で止まる
    _xe,_te,_h=simulate(_q,_mn,X0); assert len(_h)==3 and _ok(_xe,-xf,1e-5) and _r2(_te)==T and all(_ok(p[1],q,1e-3) for p,q in zip(_h,_tp[1:]))
assert len(simulate(_hi*1.001,_mn,X0)[2])==2                 # 上限を超えると 2 区間で止まる
# (5) 止まる位置だけから考えられる μ'：n 区間で止まる d を位置の条件から出し、折り返し点で動き出すかを確かめる
_five=[]
for _N in range(1,40):
    for _x_end in (xf,-xf):                                  # |X0-2nd| = 0.020
        _dd=(X0-_x_end)/(2*_N); _p5=_tn(_dd,_N)
        if _p5[-1]>0: continue                               # 止まる位置は x=-0.020
        _low=max(_dd,xf); _top=min([X0]+[abs(q) for q in _p5[1:-1]])      # μmg/k の範囲：μ≧μ'、終点で止まる ／ 途中では止まらない
        # 各区間は、動き出す向き（原点に向かう向き）が左・右と交互でなければならない
        if _low<_top*(1-1e-9) and all((-1)**j*q>0 for j,q in enumerate(_p5[:-1])): _five.append((_N,_dd,_low,_top))
assert [q[0] for q in _five]==[1,2]+list(range(3,40,2)), _five
_m5=[k*q[1]/(m*g) for q in _five]
assert [_r2(q) for q in _m5[:5]]==[.61,.41,.20,.12,.087], _m5[:5]      # 登録した答えの値
for _N,_dd,_low,_top in _five[:5]:                           # 数値積分：区間の数と止まる位置
    _xe,_te,_h=simulate(k*(_low+_top)/2/(m*g),k*_dd/(m*g),X0); assert len(_h)==_N and _ok(_xe,-xf,1e-4), _N
