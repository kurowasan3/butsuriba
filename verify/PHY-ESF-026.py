# PHY-ESF-026 検証: 一様帯電球（トムソン型原子）の電子を一様電場で引き出す
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
k,e,R,E,x=sp.symbols('k e R E x',positive=True)
K=k*e**2/R**3
Uin=K*x**2/2; C=sp.symbols('C'); Cs=sp.solve(sp.Eq(Uin.subs(x,R),-k*e**2/R+C),C)[0]
Uout=-k*e**2/x+Cs; print('C=',Cs)
# 急に電場: 全エネルギー0, 最大変位 2eE/K
E1=sp.solve(sp.Eq(2*e*E/K,R),E)[0]; print('E1=',E1)
Ut=Uout-e*E*x; xs=sp.solve(sp.diff(Ut,x),x)[0]; Umax=sp.simplify(Ut.subs(x,xs))
E2=sp.solve(sp.Eq(Umax,0),E)[0]; print('x*=',xs,' Umax=',Umax,' E2=',E2,' x*(E2)/R=',sp.simplify(xs.subs(E,E2)/R))
E3=sp.solve(sp.Eq(e*E/K,R),E)[0]; print('E3 (slow)=',E3)
Ev=sp.Rational(27,50)*k*e/R**2
xm=sp.solve(sp.Eq(Ut.subs(E,Ev),0),x); print('turning points with E=27/50 ke/R^2:',[sp.simplify(r/R) for r in xm])
# 数値（k=e=m=R=1）
def force(xx,Ev):  # 電子に働く力（+x 向きを正）
    return (-xx if abs(xx)<=1 else -np.sign(xx)/xx**2)+Ev
def run(Ev,T=200):
    s=solve_ivp(lambda t,y:[y[1],force(y[0],Ev)],[0,T],[0,0],rtol=1e-10,atol=1e-12,max_step=0.01)
    return s.y[0].max()
for Ev in [0.49,0.51,0.54,0.56,0.5625-1e-3,0.5625+1e-3]:
    print('E=',Ev,' max x=',run(Ev))
# ゆっくり増やす: E=eps*t
for eps in [1e-3,3e-4]:
    def rhs(t,y): return [y[1],force(y[0],eps*t)]
    ev=lambda t,y:y[0]-3; ev.terminal=True
    s=solve_ivp(rhs,[0,2/eps],[0,0],events=ev,rtol=1e-10,atol=1e-12,max_step=0.05)
    # 球の外へ出た瞬間の電場
    xs_=s.y[0]; idx=np.argmax(xs_>1.0)
    print('slow ramp eps',eps,' E when leaving sphere',eps*s.t[idx],' E at escape(x=3)',eps*s.t_events[0][0])

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar
_X=sp.symbols('_X',positive=True)
_qin=lambda r:sp.integrate(4*sp.pi*_X**2*e/(sp.Rational(4,3)*sp.pi*R**3),(_X,0,r))      # 半径 r の内側の電荷
_y=sp.symbols('_y',positive=True)
_Ui=sp.integrate(k*e*_qin(_y)/_y**2,(_y,0,x)); _Uo=_Ui.subs(x,R)+sp.integrate(k*e**2/_y**2,(_y,R,x))
# 以下は数値：全位置エネルギー Ut(ξ)=U−eEx を ke²/R の単位で（ξ=x/R，E は ke/R² の単位で w）。力を積分して作り，走査で調べる
_f=lambda z:min(z,1.)**3/z**2 if z else 0.
_Us=lambda z:quad(_f,0,min(z,1.),epsabs=1e-13)[0]+(quad(_f,1.,z,epsabs=1e-13)[0] if z>1 else 0.)
_G=np.linspace(0,6,2401); _UG=np.array([_Us(z) for z in _G])
def _turn(w):                           # O から静かに出た電子の最も遠い点（はじめて Ut=0 に戻る点）。戻らなければ無限大
    y=_UG-w*_G; j=[i for i in range(1,len(_G)-1) if y[i]<0<=y[i+1]]
    return brentq(lambda z:_Us(z)-w*z,_G[j[0]],_G[j[0]+1],xtol=1e-13) if j else np.inf
_top=lambda w:minimize_scalar(lambda z:-(_Us(z)-w*z),bounds=(1.,5.),method='bounded',options=dict(xatol=1e-10))
_w1=brentq(lambda w:_turn(w)-1,.3,.55,xtol=1e-12)
_w2=brentq(lambda w:_top(w).fun,.5,.9,xtol=1e-13)
_w3=max(_f(z) for z in _G)              # 電場の力が正電荷の引く力の最大値に届くと，つり合いの点がなくなる
_u=lambda w:(lambda s:w*s[k]*s[e]/s[R]**2)
_vals=[{k:2.1,e:.7,R:1.3,x:.9},{k:.6,e:1.9,R:.47,x:.31}]
check(__file__, [('1','0≦x≦RのときのU',_Ui), ('1','x≧RのときのU',_Uo), ('2','E_1',_u(_w1)), ('3','E_2',_u(_w2)),
                 ('3','Oからの距離',lambda s:brentq(lambda z:_f(z)-_w2,1.,5.,xtol=1e-13)*s[R]), ('4','最も遠い点の距離',lambda s:_turn(27/50)*s[R]), ('5','E_3',_u(_w3))], vals=_vals)
_tex=[('5 E3/E2',lambda s:_w3/_w2,lambda s:16/9)]                     # 記述欄の式（名前、計算、答え）
for _n,_c,_a in _tex:
    for _s in _vals: assert abs(_c(_s)/_a(_s)-1)<1e-6, _n
for _z in (.3,.9,1.7,4.): assert abs(_Us(_z)-float((_Ui if _z<1 else _Uo).subs({k:1,e:1,R:1,x:_z})))<1e-10
_W=np.linspace(.02,1.2,60)
assert all((_turn(w)<=1)==(w<=_w1) and np.isinf(_turn(w))==(w>_w2) for w in _W)               # 出ない／出て戻る／飛び去る の境
assert _G[int(np.argmax([_f(z) for z in _G]))]==1.                                            # 力が最大なのは球面
for w in (.2,.7,.95):                                                                         # つり合いは球内（安定）と球外（不安定）の2つだけ
    _q=np.array([w-_f(z) for z in _G]); _c=np.nonzero(np.diff(np.sign(_q)))[0]; _c=[i for i in _c if _q[i]!=0]
    assert len(_c)==2 and _G[_c[0]]<1<_G[_c[1]] and _q[_c[0]]>0>_q[_c[1]-3]
# 運動方程式（k=e=m=R=1）
def _go(w,T=60):
    ev=lambda t,y:y[1]; ev.direction=-1; ev.terminal=True; far=lambda t,y:y[0]-10; far.terminal=True
    return solve_ivp(lambda t,y:[y[1],force(y[0],w)],[0,T],[1e-12,1e-12],events=[ev,far],rtol=1e-10,atol=1e-12,max_step=.05)
for w in (.3,.49,.51,.54,.56,.5615): _o=_go(w); assert _o.status==1 and abs(_o.y[0,-1]-_turn(w))<1e-5,(w,_o.y[0,-1],_turn(w))
_o=_go(_w2*(1+1e-4)); _j=(_o.y[0]>.5)&(_o.y[0]<5); _p=_o.y[0][_j][np.argmin(_o.y[1][_j])]; print('速さ最小の位置',_p); assert _o.y[0,-1]>9.9 and abs(_p-4/3)<1e-2
assert abs(eps*s.t[idx]-_w3)<3e-3 and abs(eps*s.t_events[0][0]-_w3)<5e-3                       # ゆっくり増やした数値積分
