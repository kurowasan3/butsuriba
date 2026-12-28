# P56-1 鏡像電荷：接地導体球と点電荷
import sympy as sp
import numpy as np
from scipy.integrate import solve_ivp
k,q,R,D,m,th,r=sp.symbols('k q R D m theta r',positive=True)
qp,b=sp.symbols('qp b',positive=True)
# (1) 球面上 V=0 となる像電荷 -qp at distance b
# 点 (R cos th, R sin th) と (D,0),(b,0) の距離
d1=sp.sqrt(R**2+D**2-2*R*D*sp.cos(th)); d2=sp.sqrt(R**2+b**2-2*R*b*sp.cos(th))
sol=sp.solve([sp.Eq(q/(D-R),qp/(R-b)), sp.Eq(q/(D+R),qp/(R+b))],[qp,b],dict=True)
print('(1)',sol)
s=sol[0]
V=k*q/d1-k*s[qp]/d2.subs(b,s[b])
print('V on sphere check:',[sp.N(V.subs({k:1,q:1,R:1,D:3,th:t})) for t in [0.3,1.2,2.5]])
# (2) 誘導電荷 = 像電荷（ガウス）: 数値で表面電荷を積分
# 表面電荷密度 sigma = eps0 E_r(外側) ; 4πk eps0=1 → sigma = E_r/(4πk)
import math
kk,qq,RR,DD=1.0,1.0,1.0,3.0
qi=qq*RR/DD; bi=RR**2/DD
def Er(t):
    x,y=RR*math.cos(t),RR*math.sin(t)
    tot=0
    for (Q,x0) in [(qq,DD),(-qi,bi)]:
        dx,dy=x-x0,y; dd=math.hypot(dx,dy)
        tot+=kk*Q*(dx*math.cos(t)+dy*math.sin(t))/dd**3
    return tot
from scipy.integrate import quad
Qind=quad(lambda t: Er(t)/(4*math.pi*kk)*2*math.pi*RR**2*math.sin(t),0,math.pi)[0]
print('(2) induced charge numeric',Qind,' expected',-qq*RR/DD)
F=k*q*s[qp]/(D-s[b])**2
print('(2) F=',sp.simplify(F))
# (3) 無限遠から D まで運ぶ外力の仕事 W = -∫_inf^D F dD (引力なので外力は外向き F の逆)
Dp=sp.symbols('Dp',positive=True)
Fa=sp.integrate(F.subs(D,Dp),Dp)
W=sp.simplify(Fa.subs(Dp,D)-sp.limit(Fa,Dp,sp.oo))  # W_ext=∫_inf^D (+F)dD'
print('(3) W_ext from inf=',sp.simplify(W))
naive=-k*q*s[qp]/(D-s[b])
print('    naive q*V_image=',sp.simplify(naive),' ratio',sp.simplify(W/naive))
# 別解：エネルギー = (1/2) q V_image(位置) を確認（同じ式）
# (4) 3R -> 2R speed
U=sp.simplify(W)
v=sp.sqrt(2*(U.subs(D,3*R)-U.subs(D,2*R))/m)
print('(4) v=',sp.simplify(v))
# 数値積分
kk,qq,RR,mm=1.0,1.0,1.0,1.0
def f(t,y):
    x,vx=y
    return [vx,-kk*qq**2*RR*x/(x**2-RR**2)**2/mm]
ev=lambda t,y:y[0]-2*RR; ev.terminal=True
so=solve_ivp(f,[0,100],[3*RR,0],events=ev,rtol=1e-11,atol=1e-12)
print('numeric v at 2R',abs(so.y_events[0][0][1]),' formula',math.sqrt(5/24))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{k:1.3,q:.7,R:.6,D:1.45,m:.38}, {k:.8,q:2.1,R:1.7,D:2.6,m:2.3}]
_n=np.arange(400)
# 像電荷を使わない計算：点電荷の電位 kqΣ r^n/D^(n+1) P_n を、球面上で打ち消す誘導電荷の各次数の和
_Fs=lambda v,x: v[k]*v[q]**2*float(np.sum((_n+1)*(v[R]/x)**(2*_n+1)))/x**2                 # 点電荷が受ける引力
_Wq=lambda v,x: -quad(lambda s_:_Fs(v,x/s_)*x/s_**2,0,1,epsabs=1e-13,epsrel=1e-11)[0]      # 無限遠から運ぶ外力の仕事（s=x/D'）
def _ind(v):                             # 誘導電荷の総和：σ(θ) を球面上で積分
    P_=lambda u: np.polynomial.legendre.legval(u,-(2*_n[:200]+1)*(v[R]/v[D])**(_n[:200]+1))*v[q]/(4*math.pi*v[R]**2)
    u,w=np.polynomial.legendre.leggauss(300); sg=P_(u); return u,w*sg*2*math.pi*v[R]**2
def _Vi(v,x):                # 誘導電荷が軸上の点 x につくる電位（輪の和）
    u,dq=_ind(v); return v[k]*float(np.sum(dq/np.sqrt(v[R]**2+x*x-2*v[R]*x*u)))
_spd=lambda v: math.sqrt(2/v[m]*quad(lambda x:_Fs(v,x),2*v[R],3*v[R],epsrel=1e-11)[0])
for _v in _vals: _v["V'"]=_Vi(_v,_v[D])
check(__file__, [('1',"q'",s[qp]), ('1','b',s[b]), ('2','Q_ind',lambda v:float(_ind(v)[1].sum())), ('2','F',lambda v:_Fs(v,v[D])),
                 ('3',1,lambda v:_Wq(v,v[D])), ('3',2,lambda v:_Wq(v,v[D])), ('4','v',_spd)], vals=_vals)
for _v in _vals:
    _w={a_:b_ for a_,b_ in _v.items() if not isinstance(a_,str)}
    for _t in np.linspace(.05,3.1,9): assert abs(float(V.subs(_w).subs(th,_t)))<1e-9      # (1) 球面全体で 0
    for _x in (0.,.4*_v[R],-.7*_v[R]):                                                     # 誘導電荷＋点電荷：導体内部の電位は 0
        assert abs(_Vi(_v,_x)+_v[k]*_v[q]/(_v[D]-_x))<1e-6
    _e=lambda t,y:y[0]-2*_v[R]
    _e.terminal=True
    _f=solve_ivp(lambda t,y:[y[1],-_Fs(_v,y[0])/_v[m]],[0,1e3],[3*_v[R],0],events=_e,rtol=1e-10,atol=1e-12)
    assert _ok(-_f.y_events[0][0][1],_spd(_v))                                            # (4) 運動方程式
    _u,_dq=_ind(_v); _x=_v[D]                                                              # 誘導電荷の輪が点電荷を引く力の和
    assert _ok(-_v[k]*_v[q]*np.sum(_dq*(_x-_v[R]*_u)/(_v[R]**2+_x*_x-2*_v[R]*_x*_u)**1.5),_Fs(_v,_x))
    _b=lambda x:_v[k]*_v[q]**2*(_v[R]/_v[D])/(x-_v[R]**2/_v[D])**2                          # 最終状態の誘導電荷を固定したときの力
    assert all(_Fs(_v,x)<_b(x) for x in _v[D]*np.linspace(1.001,30,400))                   # (3) 途中の力はいつも弱い
    assert abs(_Wq(_v,_v[D]))<abs(_v[q]*_v["V'"])
