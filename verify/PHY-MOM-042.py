# PHY-MOM-042 検証：2つの台をつなぐ糸の中央のおもり（中点の束縛＋水平運動量保存）
import sympy as sp
import numpy as np
from scipy.integrate import solve_ivp
M,g,s,L=sp.symbols('M g s L',positive=True)
t=sp.symbols('t')
x1=sp.Function('x1')(t); th=sp.Function('th')(t)
x2=x1+2*s*sp.cos(th)
X=(x1+x2)/2; Y=L-s*sp.sin(th)
KE=sp.Rational(1,2)*M*x1.diff(t)**2+sp.Rational(1,2)*2*M*x2.diff(t)**2+sp.Rational(1,2)*M*(X.diff(t)**2+Y.diff(t)**2)
PE=M*g*Y
Lag=KE-PE
eqs=[sp.diff(Lag.diff(q.diff(t)),t)-Lag.diff(q) for q in (x1,th)]
a1,a2=sp.symbols('a1 a2'); v1,v2,q1,q2=sp.symbols('v1 v2 q1 q2')
rep={x1.diff(t,2):a1,th.diff(t,2):a2}
rep2={x1.diff(t):v1,th.diff(t):v2,x1:q1,th:q2}
E=[e.subs(rep).subs(rep2) for e in eqs]
sol=sp.solve(E,[a1,a2],dict=True)[0]
f=sp.lambdify((q1,q2,v1,v2,M,g,s,L),[sol[a1],sol[a2]])
Mv,gv,sv,Lv=1.0,9.8,1.0,2.0
def rhs(tt,y):
    A=f(y[0],y[1],y[2],y[3],Mv,gv,sv,Lv); return [y[2],y[3],A[0],A[1]]
ev=lambda tt,y: y[1]-np.pi/6; ev.terminal=False
ev2=lambda tt,y: y[1]-(np.pi/2-1e-6); ev2.terminal=True
r=solve_ivp(rhs,[0,5],[0,1e-7,0,1e-7*0],events=[ev,ev2],rtol=1e-11,atol=1e-13,dense_output=True)
# 初期条件: θ=0 から静かに（θ=0 は不安定なつり合いではなく重力で下がる：θ'' > 0 を確認）
print('initial accel',f(0,1e-7,0,0,Mv,gv,sv,Lv))
y6=r.y_events[0][0]
VP=y6[2]; VQ=VP+(-2*sv*np.sin(y6[1])*y6[3])
print('theta=pi/6: VP=',VP,' analytic',5/2*np.sqrt(gv*sv/23),'  VQ/VP=',VQ/VP)
# 張力：M x1''=T_P cosθ, 2M x2''=-T_Q cosθ
A=f(*y6,Mv,gv,sv,Lv)
x1dd=A[0]; th_,thd_=y6[1],y6[3]
x2dd=x1dd-2*sv*(np.cos(th_)*thd_**2+np.sin(th_)*A[1])
TP=Mv*x1dd/np.cos(th_); TQ=-2*Mv*x2dd/np.cos(th_)
print('T_P=',TP,' analytic',550*Mv*gv/529,'  T_Q/T_P=',TQ/TP)
yf=r.y_events[1][0]
print('near pi/2: VP=',yf[2],' analytic',5*np.sqrt(gv*sv/22))
X0=(0+0+2*sv)/2; Xf=(yf[0]+yf[0]+2*sv*np.cos(yf[1]))/2
print('R horizontal displacement',Xf-X0,' analytic s/4=',sv/4)
# 張力が常に正
ts=np.linspace(r.t[0]+1e-3,r.t[-1]-1e-3,400); mn=1e9
for tt in ts:
    y=r.sol(tt); A=f(*y,Mv,gv,sv,Lv); mn=min(mn,Mv*A[0]/np.cos(y[1]))
print('min T_P over motion',mn)
# エネルギー保存
def energy(y):
    x1v,thv,v1v,w=y; x2d=v1v-2*sv*np.sin(thv)*w; Xd=(v1v+x2d)/2; Yd=-sv*np.cos(thv)*w
    return 0.5*Mv*v1v**2+0.5*2*Mv*x2d**2+0.5*Mv*(Xd**2+Yd**2)+Mv*gv*(Lv-sv*np.sin(thv))
print('energy drift',energy(yf)-energy(r.y[:,0]))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_P,_Q,_h,_w=sp.symbols('V_P V_Q theta _w'); _Tp,_Tq,_A,_z=sp.symbols('_Tp _Tq _A _z')
# (1) 中点の束縛：x2-x1=2s cosθ を微分して θ' を消す
_om=sp.solve(sp.Eq(_Q-_P,-2*s*sp.sin(_h)*_w),_w)[0]
_vx=(_P+_Q)/2; _vy=sp.diff(L-s*sp.sin(_h),_h)*_om
# (2) 水平方向の運動量保存  (3) 台の運動方程式 M A=T_P cosθ、2M(A_Q)=-T_Q cosθ
_VQ=sp.solve(sp.Eq(M*_P+2*M*_Q+M*_vx,0),_Q)[0]
_AQ=_VQ.subs(_P,_A); _tp=M*_A/sp.cos(_h); _tq=-2*M*_AQ/sp.cos(_h)
# (4) エネルギー保存から V_P(θ)^2  (5) A_P=(1/2)d(V_P^2)/dθ・θ'/V_P
_KE=(M*_P**2+2*M*_Q**2+M*(_vx**2+_vy**2)).subs(_Q,_VQ)/2
_V2=sp.simplify(M*g*s*sp.sin(_h)/sp.simplify(_KE/_P**2))
_Ap=sp.diff(_V2,_h)/2*sp.simplify(_om.subs(_Q,_VQ)/_P)
_6=sp.pi/6; _Vp6=sp.sqrt(_V2.subs(_h,_6)); _Tp6=sp.simplify((_Ap/sp.cos(_h)*M).subs(_h,_6)); _Vpe=sp.sqrt(sp.limit(_V2,_h,sp.pi/2))
# (6) 重心の水平位置は不変：初め P 0、R s、Q 2s。最後は全部 _z
_dx=sp.solve(sp.Eq(M*0+M*s+2*M*2*s,4*M*_z),_z)[0]-s; assert _dx.subs(s,1)>0   # 右向き
check(__file__, [('1','水平成分',_vx), ('1','鉛直成分',_vy), ('2','V_Q',_VQ), ('3','T_Q/T_P',sp.simplify(_tq/_tp)), ('4','V_P',_Vp6), ('5','T_P',_Tp6),
                 ('6','V_P',_Vpe), ('6',2,_dx)],
      vals=[{M:1.7,g:9.8,s:.63,L:1.1,_P:2.3,_Q:-.9,_h:.71}, {M:.45,g:9.8,s:1.9,L:2.6,_P:1.1,_Q:-2.7,_h:1.2}])
# 数値積分（ラグランジュ方程式）
_n={M:Mv,g:gv,s:sv}
assert _ok(VP,_Vp6.subs(_n)) and _ok(VQ/VP,_VQ.subs(_P,1)) and _ok(TP,_Tp6.subs(_n)) and _ok(TQ/TP,sp.simplify(_tq/_tp)) and mn>0
assert _ok(yf[2],_Vpe.subs(_n),1e-4) and _ok(Xf-X0,_dx.subs(_n),1e-4)
