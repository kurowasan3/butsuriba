# T20191-1: inverted pendulum on cart, transport by three half-period SHM segments
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
t,g,l,th1=sp.symbols('t g ell theta1',positive=True)
w=sp.sqrt(g/l); Th=sp.pi/w
# segments (local time s in [0,Th])
seg=[th1/2*(1-sp.cos(w*t)), th1*sp.cos(w*t), -th1/2*(1+sp.cos(w*t))]
# check continuity of theta and theta'
for i in range(2):
    print('cont',sp.simplify(seg[i].subs(t,Th)-seg[i+1].subs(t,0)), sp.simplify(sp.diff(seg[i],t).subs(t,Th)-sp.diff(seg[i+1],t).subs(t,0)))
print('start/end', seg[0].subs(t,0), sp.diff(seg[0],t).subs(t,0), sp.simplify(seg[2].subs(t,Th)), sp.simplify(sp.diff(seg[2],t).subs(t,Th)))
# cart acceleration a = g th - l th''
acc=[sp.simplify(g*s-l*sp.diff(s,t,2)) for s in seg]; print('a(t) segments:',acc)
print('a(0+)=',acc[0].subs(t,0))
# cart velocity/position by integration
v=0; x=0; X=[];V=[]
for a in acc:
    vt=v+sp.integrate(a,(t,0,t)); xt=x+sp.integrate(vt,(t,0,t))
    V.append(sp.simplify(vt)); X.append(sp.simplify(xt))
    v=sp.simplify(vt.subs(t,Th)); x=sp.simplify(xt.subs(t,Th))
print('final v=',v,' final x=',sp.simplify(x))
print('v at end seg1:',sp.simplify(V[0].subs(t,Th)))
# max speed in seg2
vs2=V[1]; print('v seg2:',vs2, ' at Th/2:',sp.simplify(vs2.subs(t,Th/2)))
print('integral theta total:',sp.simplify(sum(sp.integrate(s,(t,0,Th)) for s in seg)))
# numeric: simulate nonlinear-free linear system with prescribed a(t) and check theta follows, and cart speed max
gv,lv,t1=9.8,1.0,0.05; wv=np.sqrt(gv/lv); Tv=np.pi/wv
def afun(tt):
    k=int(min(tt//Tv,2)); s=tt-k*Tv
    return [gv*t1/2*(1-2*np.cos(wv*s)), 2*gv*t1*np.cos(wv*s), -gv*t1/2*(1+2*np.cos(wv*s))][k]
# check acc expressions numerically equal sympy
f=[sp.lambdify(t,a.subs({g:gv,l:lv,th1:t1})) for a in acc]
print([ (f[k](0.3), afun(k*Tv+0.3)) for k in range(3)])
def rhs(tt,y):
    th,om,xc,vc=y; a=afun(tt)
    return [om,(gv*th-a)/lv,vc,a]
sol=solve_ivp(rhs,[0,3*Tv],[0,0,0,0],max_step=1e-3,rtol=1e-10,atol=1e-12)
print('numeric final theta,omega,x,v:',sol.y[:,-1], ' pred x=',np.pi**2*lv*t1)
print('numeric max v:',sol.y[3].max(),' pred:',gv*t1/wv*(np.pi/2+2), ' min v:',sol.y[3].min())
# nonlinear check with exact inverted pendulum eq l th''= g sin th - a cos th
def rhsn(tt,y):
    th,om,xc,vc=y; a=afun(tt)
    return [om,(gv*np.sin(th)-a*np.cos(th))/lv,vc,a]
soln=solve_ivp(rhsn,[0,3*Tv],[0,0,0,0],max_step=1e-3,rtol=1e-10,atol=1e-12)
print('nonlinear final:',soln.y[:,-1])

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_q,_x,_a,_th,_b,_m,_th2=sp.symbols('_q _x a theta _b _m theta_2')
_Q,_X=sp.Function('_Q')(t),sp.Function('_X')(t)
_L=_m/2*(sp.diff(_X+l*sp.sin(_Q),t)**2+sp.diff(l*sp.cos(_Q),t)**2)-_m*g*l*sp.cos(_Q)      # 台車の位置 X(t) を与えた振子のラグランジアン
_eq=(sp.diff(sp.diff(_L,_Q.diff(t)),t)-sp.diff(_L,_Q)).subs({_Q.diff(t,2):_b,_X.diff(t,2):_a}).subs(_Q.diff(t),0).subs(_Q,_th)
_eq=sp.simplify(_eq).subs({sp.sin(_th):_th,sp.cos(_th):1}); _be=sp.solve(sp.expand(_eq),_b)[0]                          # 小さい傾き
_sg=[th1/2*(1-sp.cos(w*t)), (th1+_th2)/2+(th1-_th2)/2*sp.cos(w*t), _th2/2*(1+sp.cos(w*t))]    # θ2 を決めずに区間①〜③
_ac=[sp.solve(sp.Eq(sp.diff(_s,t,2),_be.subs(_th,_s)),_a)[0] for _s in _sg]                  # そのように動かすための台車の加速度
_dv=[sp.integrate(_c,(t,0,Th)) for _c in _ac]
_t2=sp.solve(sp.Eq(sum(_dv),0),_th2)[0]                                                    # 最後に台車が止まる
_v=_y=0; _vs=[]
for _c in _ac:
    _vt=_v+sp.integrate(_c,(t,0,t)); _vs.append(_vt.subs(_th2,_t2)); _y=_y+sp.integrate(_vt,(t,0,Th)); _v=_vt.subs(t,Th)
_D=_y.subs(_th2,_t2); _tm=Th/2; assert sp.simplify(_ac[1].subs(_th2,_t2).subs(t,_tm))==0      # 加速度 0 の時刻で速さ最大
_vm=_vs[1].subs(t,_tm)
_vals=[{g:9.8,l:1.3,'l':1.3,th1:.06,_th:.043,_a:.7,_th2:-.021,t:.31}, {g:9.8,l:.57,'l':.57,th1:.11,_th:-.08,_a:-1.9,_th2:.05,t:.62}]
check(__file__, [('1','β',_be), ('3','θ_2',_t2), ('4','t=0 の直後の a の大きさ',-_ac[0].subs(t,0)), ('5','D',_D), ('5','速さの最大値',_vm)], vals=_vals)
_Tp=2*sp.pi*sp.sqrt(l/g)
_tex=[('1 水平加速度',_a+l*_be,g*_th), ('4 a(t)',_ac[0],g*th1/2*(1-2*sp.cos(2*sp.pi*t/_Tp)))]
_tex+=[('2 速度の変化 %d'%(_i+1),_dv[_i],g*sp.integrate(_sg[_i],(t,0,Th))) for _i in range(3)]      # g × θ-t グラフの面積
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
assert _ac[0].subs(t,0).subs(_vals[0])<0                     # はじめは負の向き
_num={g:gv,l:lv,th1:t1}                                      # 数値積分
assert _ok(sol.y[2,-1],_D.subs(_num),1e-5) and abs(sol.y[3,-1])<1e-6 and abs(sol.y[0,-1])<1e-6 and abs(sol.y[1,-1])<1e-6
assert _ok(np.abs(sol.y[3]).max(),_vm.subs(_num),1e-5)
