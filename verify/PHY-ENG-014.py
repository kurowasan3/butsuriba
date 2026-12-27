# PHY-ENG-014 検証: 一定の力で引かれる A と糸でつながる B,C（V字）
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
t=sp.symbols('t'); M,m,L,F=sp.symbols('M m L F',positive=True)
x=sp.Function('x')(t); p=sp.Function('p')(t)
xd,pd=x.diff(t),p.diff(t)
# B=(x-L cos p, L sin p), C=(x-L cos p,-L sin p)
T=sp.Rational(1,2)*M*xd**2+m*((xd+L*sp.sin(p)*pd)**2+(L*sp.cos(p)*pd)**2)
V=-F*x
Lg=T-V
eqs=[sp.diff(Lg.diff(q.diff(t)),t)-Lg.diff(q) for q in (x,p)]
a1,a2=sp.symbols('a1 a2')
sol=sp.solve([e.subs({x.diff(t,2):a1,p.diff(t,2):a2}) for e in eqs],[a1,a2],dict=True)[0]
X,P,XD,PD=sp.symbols('X P XD PD')
rep={xd:XD,pd:PD,x:X,p:P}
f1=sp.lambdify((X,P,XD,PD,M,m,L,F),sol[a1].subs(rep))
f2=sp.lambdify((X,P,XD,PD,M,m,L,F),sol[a2].subs(rep))
def run(Mv,mv,Lv,Fv,th0):
    def rhs(tt,y): return [y[2],y[3],f1(*y,Mv,mv,Lv,Fv),f2(*y,Mv,mv,Lv,Fv)]
    ev=lambda tt,y:y[1]; ev.terminal=True; ev.direction=-1
    s=solve_ivp(rhs,[0,100],[0,th0,0,0],events=ev,rtol=1e-11,atol=1e-12,dense_output=True)
    ts=s.t_events[0][0]; yE=s.y_events[0][0]
    # 張力: A の運動方程式 M a_A = F - 2 T cos p
    Ts=[]
    for tt in np.linspace(0,ts,400):
        y=s.sol(tt); aA=f1(*y,Mv,mv,Lv,Fv); Ts.append((Fv-Mv*aA)/(2*np.cos(y[1])))
    return ts,yE,min(Ts),Ts[-1],s
for (Mv,mv,Lv,Fv,th0) in [(2,1,1,1,np.pi/3),(1,1,1,3,1.2),(3,0.5,2,1,0.5)]:
    ts,yE,Tmin,Tend,s=run(Mv,mv,Lv,Fv,th0)
    w=abs(Lv*yE[3]); u=yE[2]
    w2=2*Fv*Lv*(1-np.cos(th0))/(Mv+2*mv)
    xA=Fv*ts**2/(2*(Mv+2*mv))+2*mv*Lv*(1-np.cos(th0))/(Mv+2*mv)
    Tf=mv*(Mv*w2/Lv+Fv)/(Mv+2*mv)
    print('w^2 num/formula',w**2,w2,' u num/formula',u,Fv*ts/(Mv+2*mv),' xA',yE[0],xA,' T_end',Tend,Tf,' Tmin',Tmin)
    # 弾性衝突後: p' -> -p'、最大半角が th0 に戻るか
    y0=yE.copy(); y0[3]=-y0[3]; y0[1]=1e-12
    def rhs(tt,y): return [y[2],y[3],f1(*y,Mv,mv,Lv,Fv),f2(*y,Mv,mv,Lv,Fv)]
    ev=lambda tt,y:y[3]; ev.terminal=True; ev.direction=-1
    s2=solve_ivp(rhs,[0,100],y0,events=ev,rtol=1e-11,atol=1e-12)
    print('  max half-angle after elastic',s2.y_events[0][0][1],'th0',th0)
# 記号計算：重心系の位置エネルギーで w^2 を別導出
th0=sp.symbols('theta0',positive=True); w=sp.symbols('w',positive=True)
# 相対運動エネルギー: A の重心に対する x 速度と B,C の y 速度（衝突時 B,C の x 速度=A と等しい → 相対KE = m w^2）
print(sp.solve(sp.Eq(m*w**2, F*2*m*L*(1-sp.cos(th0))/(M+2*m)),w))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_t1,_u,_w=sp.symbols('t_1 _u _w',positive=True)
_0={X:0,P:th0,XD:0,PD:0}
_a0=sp.simplify(sol[a1].subs(rep).subs(_0)); _S0=sp.simplify((F-M*_a0)/(2*sp.cos(th0)))        # A の運動方程式
# 重心：初めの B,C は A の L cosθ0 後ろ、衝突のときは L 後ろ
_df=sp.simplify((2*m*L-2*m*L*sp.cos(th0))/(M+2*m))
_uu=F*_t1/(M+2*m); _x1=F*_t1**2/(2*(M+2*m))+_df                                              # 重心の等加速度運動
_ww=sp.solve(sp.Eq(F*_x1,(M+2*m)*_uu**2/2+m*_w**2),_w)[0]                                    # 仕事と運動エネルギー
_S1=sp.simplify(((F-M*sol[a1].subs(rep))/2).subs({X:0,P:0,XD:_uu,PD:-_ww/L}))
_c=1-m*_ww**2*(M+2*m)/(2*m*L*F)                                                              # 重心から見た運動エネルギーが 0 になる角
check(__file__, [('1','a_0',_a0), ('1','S_0',_S0), ('3',1,_df), ('4','w',_ww), ('5','u',_uu), ('5','x_1',_x1), ('6','S_1',_S1), ('7',1,sp.acos(_c))],
      vals=[{F:2.3,M:1.7,m:.6,L:.83,th0:.92,_t1:1.4}, {F:.9,M:.52,m:1.3,L:1.9,th0:1.27,_t1:2.6}])
# 数値積分（ラグランジュ方程式）と比べる
for _p in [(2,1,1,1,np.pi/3),(1,1,1,3,1.2),(3,.5,2,1,.5)]:
    ts,yE,Tmin,Tend,s=run(*_p); _n=dict(zip((M,m,L,F,th0,_t1),(*_p,ts)))
    assert _ok(abs(_p[2]*yE[3]),_ww.subs(_n)) and _ok(yE[2],_uu.subs(_n)) and _ok(yE[0],_x1.subs(_n)) and _ok(Tend,_S1.subs(_n)) and Tmin>0
    _y=yE.copy(); _y[3]*=-1; _y[1]=1e-12; _g=lambda tt,y: y[3]
    _g.terminal=True; _g.direction=-1
    _s=solve_ivp(lambda tt,y: [y[2],y[3],f1(*y,*_p[:4]),f2(*y,*_p[:4])],[0,100],_y,events=_g,rtol=1e-11,atol=1e-12)
    assert _ok(_s.y_events[0][0][1],_p[4])
