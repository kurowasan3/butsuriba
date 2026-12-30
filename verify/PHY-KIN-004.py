# T20141-1 : 水平の長さが一定のジャンプ台（θ で発射の速さが変わる）と最大到達距離
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar
g,H,b,th,t=sp.symbols('g H b theta t',positive=True)
v2=2*g*(H-b*sp.tan(th))
s=sp.simplify(v2*sp.sin(2*th)/g)
print('s(theta)=',s)
# t=tanθ に変数変換して最大
T=sp.symbols('T',positive=True)
sT=4*(H-b*T)*T/(1+T**2)
crit=sp.solve(sp.diff(sT,T),T); print('tan theta* =',crit)
Ts=[c for c in crit if c.is_positive!=False][0]
print('tan2θ* =',sp.simplify(2*Ts/(1-Ts**2)))
smax=sp.simplify(sT.subs(T,Ts)); print('s_max=',smax,' = 2H tanθ* ?',sp.simplify(smax-2*H*Ts))
print('H=sqrt3 b: theta*=',sp.simplify(sp.atan(Ts.subs(H,sp.sqrt(3)*b))),' smax=',sp.simplify(smax.subs(H,sp.sqrt(3)*b)))
# H>>b での 45°-θ*
eps=sp.symbols('epsilon',positive=True)
thstar=sp.atan(Ts).subs(b,eps*H)
print('series 45°-θ* :',sp.series(sp.pi/4-thstar,eps,0,3))
# 数値: 実際に放物運動を積分して最大到達距離と角度を確認 (H=√3, b=1, g=9.8)
Hv,bv,gv=np.sqrt(3),1.0,9.8
def rng(theta):
    vv=np.sqrt(2*gv*(Hv-bv*np.tan(theta)))
    ev=lambda t,s:s[1]; ev.terminal=True; ev.direction=-1
    sol=solve_ivp(lambda t,s:[s[2],s[3],0,-gv],[0,10],[0,0,vv*np.cos(theta),vv*np.sin(theta)],events=ev,rtol=1e-11,atol=1e-12,first_step=1e-4)
    return sol.y_events[0][0][0]
r=minimize_scalar(lambda th:-rng(th),bounds=(0.1,1.0),method='bounded')
print('numeric optimum deg',np.degrees(r.x),' smax',-r.fun,' expected 30, 2b=2')
# 条件 H>b tanθ* が自動的に成り立つ: H-b tanθ* = H(1+tan²)/2
print('H-b tan* =',sp.simplify(H-b*Ts-H*(1+Ts**2)/2))

# 登録した答えとの照合（すべり下りる運動は運動方程式の数値積分、斜面と空中は位置を時刻で追う。エネルギー保存・答えの式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
from functools import lru_cache
@lru_cache(None)
def _bot(g_,H_):                               # 半径 H の四分円の曲面を静かにすべり下りたときの、床での速さ（接線方向の運動方程式）
    ev=lambda t,y:y[0]; ev.terminal=True
    s_=solve_ivp(lambda t,y:[y[1],-g_/H_*np.sin(y[0])],[0,99*np.sqrt(H_/g_)],[np.pi/2,0],method='DOP853',events=ev,rtol=1e-13,atol=1e-14); return abs(s_.y_events[0][0][1])*H_
def _up(g_,H_,b_,th_):                         # 斜面を減速しながら上り、P に着いたときの速さ。着く前に止まるなら nan
    u,a_,L=_bot(g_,H_),g_*np.sin(th_),b_/np.cos(th_)
    if u*u/(2*a_)<L: return np.nan             # 止まるまでに進む距離が斜面の長さに足りない
    return u-a_*(2*L/(u+np.sqrt(u*u-2*a_*L)))   # L=ut−at²/2 の小さい方の時刻
def _s(g_,H_,b_,th_): v_=_up(g_,H_,b_,th_); return v_*np.cos(th_)*(2*v_*np.sin(th_)/g_)
@lru_cache(None)
def _opt(g_,H_,b_):                            # 飛び出せる角を端まで走査して最大を探し、傾きが 0 の角まで詰める
    A=np.linspace(0,np.pi/2,2002)[1:-1]; S=np.array([_s(g_,H_,b_,q) for q in A]); i=int(np.nanargmax(S)); d_=np.diff(S[~np.isnan(S)]); assert np.sum(np.diff(np.sign(d_))!=0)==1   # 山は1つ
    f=lambda h:brentq(lambda q:_s(g_,H_,b_,q+h)-_s(g_,H_,b_,q-h),A[i-1],A[i+1],xtol=1e-14); t_=(4*f(1e-4)-f(2e-4))/3
    return t_,_s(g_,H_,b_,t_),_up(g_,H_,b_,t_)*np.cos(t_)
_c=[(np.pi/4-_opt(9.8,1.,e_)[0])/e_ for e_ in (.02,.04)]; _c1=(4*_c[0]-_c[1])/3                             # (5) b/H の1次の係数（次の次数の誤差を消す）
_sets=[dict(g=9.8,H=2.3,b=1.1,theta=.47),dict(g=3.7,H=.9,b=1.6,theta=.31)]
_a=lambda s:(s['g'],s['H'],s['b'])
check(__file__, [('1','v',lambda s:_up(*_a(s),s['theta'])),('2','s',lambda s:_s(*_a(s),s['theta'])),('4','s_max',lambda s:_opt(*_a(s))[1]),
                 ('4','速度の水平成分',lambda s:_opt(*_a(s))[2]),('5','π/4-θ^*（b/H の1次まで）',lambda s:_c1*s['b']/s['H'])], vals=_sets)
_tex=[]
for s_ in _sets:
    g_,H_,b_=_a(s_); q=brentq(lambda q:_bot(g_,H_)**2/(2*g_*np.sin(q))-b_/np.cos(q),.01,1.56,xtol=1e-14)       # 止まる所がちょうど P になる角（このとき P には速さ 0 で着く）
    _tex+=[('1 境目の tanθ',np.tan(q),H_/b_,1e-6),('3 tan2θ*',np.tan(2*_opt(g_,H_,b_)[0]),H_/b_,1e-6)]
    for r in (.2,.7,.999,1.001,1.3): assert np.isnan(_up(g_,H_,b_,np.arctan(r*H_/b_)))==(r>1)
    assert np.ptp([_opt(g_,H_,k*b_)[2] for k in (.3,1,2.5)])<1e-6*np.sqrt(g_*H_)                             # (4) 水平成分は b によらない
_q=_opt(9.8,np.sqrt(3)*.7,.7); _tex+=[('4 θ*（H=√3 b）',_q[0],np.pi/6,1e-6),('4 s_max/b（H=√3 b）',_q[1]/.7,2,1e-6)]
_g=[(np.pi/4-_opt(9.8,1.,e_)[0]-e_/2)/e_**3 for e_ in (.05,.1,.2)]; assert all(-.17<k<-.15 for k in _g)         # (5) 1次で止めた誤差は (b/H)³ の程度
for _n,_p,_r,_e in _tex: assert abs(_p-_r)<=_e*abs(_r),(_n,_p,_r)
print('PHY-KIN-004：記述の式・数値',len(_tex),'個と一致。(5) の係数',_c1)
