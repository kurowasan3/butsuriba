import sympy as sp, numpy as np
t,v,g,k=sp.symbols('t v g k',positive=True)   # k = qE/(mg)
x=v*t-k*g*t**2/2; y=-g*t**2/2
r2=sp.expand(x**2+y**2); dr2=sp.expand(sp.diff(r2,t)/t)
print('dr2/t =',sp.collect(dr2,t))
disc=sp.discriminant(dr2,t); print('disc',sp.factor(disc))
print('roots k=3',sp.solve(dr2.subs(k,3),t))
# direction range for k=3: launch angle th
th=sp.symbols('theta')
ax,ay=-3*g,-g
def mono(thv):
    vv=1.0; gg=1.0
    vx,vy=np.cos(thv),np.sin(thv)
    tt=np.linspace(1e-4,20,20001)
    X=vx*tt-1.5*tt**2; Y=vy*tt-0.5*tt**2
    R=np.hypot(X,Y); return np.all(np.diff(R)>=-1e-12)
ths=np.radians(np.linspace(-10,50,60001))
ok=np.array([mono(a) for a in ths[::50]])
bad=np.degrees(ths[::50][~ok])
print('forbidden approx',bad.min(),bad.max())
print('pred',np.degrees(np.arctan(1/3)-np.arcsin(1/3)),np.degrees(np.arctan(1/3)+np.arcsin(1/3)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_val=lambda x,s: float(x(s) if callable(x) and not hasattr(x,'subs') else sp.sympify(x).subs(s))   # 式か関数を、値の組 s で数にする
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
m,q,E=sp.symbols('m q E',positive=True)
_S=[{m:.7,q:1.3,E:2.1,g:9.8,v:3.1,t:.37,th:.4}, {m:1.9,q:.6,E:41.,g:9.8,v:5.3,t:.52,th:-1.1}]
_ax,_ay=-q*E/m,-g                                       # 電場は −x 向き、重力は −y 向き
_u=sp.symbols('u',positive=True)
_pos=[sp.integrate(c+sp.integrate(A,(_u,0,_u)),(_u,0,t)) for c,A in ((v*sp.cos(th),_ax),(v*sp.sin(th),_ay))]
_R2=sp.expand(_pos[0]**2+_pos[1]**2)
check(__file__, [('1','r^2',_R2.subs(th,0))], vals=[{k_:x for k_,x in s.items() if k_ is not th} for s in _S])
for _s in _S:                                           # 運動方程式の数値積分とも比べる
    _o=solve_ivp(lambda tt,z:[z[2],z[3],-_s[q]*_s[E]/_s[m],-_s[g]],[0,_s[t]],[0,0,_s[v]*np.cos(_s[th]),_s[v]*np.sin(_s[th])],rtol=1e-11,atol=1e-13).y[:,-1]
    assert abs(_o[0]**2+_o[1]**2-float(_R2.subs(_s)))<1e-8
_f=sp.lambdify((t,m,q,E,g,v,th),sp.expand(sp.diff(_R2,t)/t))      # (r^2 の変化率)/t。t>0 での符号が r の増減
def _slack(s,Ev,thv):    # t>0 での最小値（走査して、最小の近くを細かくする）
    A=np.hypot(s[q]*Ev/s[m],s[g]); tm=6*s[v]/A; z=np.linspace(0,tm,2001)[1:]
    for _ in range(2): i=np.argmin(_f(z,s[m],s[q],Ev,s[g],s[v],thv)); h=z[1]-z[0]; z=np.linspace(max(z[i]-h,1e-12),z[i]+h,2001)
    return _f(z,s[m],s[q],Ev,s[g],s[v],thv).min()/s[v]**2
_x3=lambda s:3*s[m]*s[g]/s[q]
def _bis(f,lo,hi):       # f の符号が変わる点が範囲の中に1つだけであることを見てから求める
    z=np.linspace(lo,hi,400); y_=np.array([f(x) for x in z]); i=np.nonzero(y_[:-1]*y_[1:]<0)[0]; return [brentq(f,z[j],z[j+1],xtol=1e-12) for j in i]
def _Emax(s): r_=_bis(lambda Ev:_slack(s,Ev,0.),0,30*s[m]*s[g]/s[q]); assert len(r_)==1 and _slack(s,.5*r_[0],0.)>0>_slack(s,1.1*r_[0],0.); return r_[0]
def _dec(s): r_=_bis(lambda x:_f(x,s[m],s[q],_x3(s),s[g],s[v],0.),1e-9,9*s[v]/s[g]); assert len(r_)==2 and _f(.45*s[v]/s[g],s[m],s[q],_x3(s),s[g],s[v],0.)<0; return r_
def _ths(s): r_=_bis(lambda x:_slack(s,_x3(s),x),-np.pi,np.pi); assert len(r_)==2 and _slack(s,_x3(s),0.)<0; return r_     # −180°〜180° で禁止範囲は1つ
_tex=[('2 E の上限',_Emax,2*sp.sqrt(2)*m*g/q,_S), ('3 始まり',lambda s:_dec(s)[0],2*v/(5*g),_S), ('3 終わり',lambda s:_dec(s)[1],v/(2*g),_S),
      ('4 下側',lambda s:_ths(s)[0],sp.atan(sp.Rational(1,3))-sp.asin(sp.Rational(1,3)),_S), ('4 上側',lambda s:_ths(s)[1],sp.atan(sp.Rational(1,3))+sp.asin(sp.Rational(1,3)),_S),
      ('4 下側の度',lambda s:round(np.degrees(_ths(s)[0]),1),-1.0,_S), ('4 上側の度',lambda s:round(np.degrees(_ths(s)[1]),1),37.9,_S)]
for _n,_c,_f2,_vs in _tex:
    for _s in _vs: assert abs(_val(_c,_s)-_val(_f2,_s))<=1e-6*abs(_val(_f2,_s)), _n
print('θ の境目(度)',np.degrees(_ths(_S[0]))); print('PHY-ESF-014：記述欄の式',len(_tex),'個と一致')
