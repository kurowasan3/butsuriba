# J078-1 検証：点波源からの屈折波の波面（境界上の交点の速さと見かけの波源）
import sympy as sp, numpy as np
from scipy.optimize import minimize_scalar
V,d,t,a=sp.symbols('V d t alpha',positive=True)
# (1) x_T(t), u_T
xT=sp.sqrt(V**2*t**2-d**2); uT=sp.diff(xT,t)
sini=xT/(V*t); print('uT*sin i =',sp.simplify(uT*sini))
# (2) sin theta = (V/2)/uT
print('sin theta / sin i =',sp.simplify((V/2/uT)/sini))
# 波面のパラメータ表示（入射角 alpha の射線）
b=sp.asin(sp.sin(a)/2)
tau=t-d/(V*sp.cos(a)); s=V/2*tau
X=d*sp.tan(a)+s*sp.sin(b); Y=-s*sp.cos(b)
t1=2*d/V
Xs=X.subs(t,t1); Ys=Y.subs(t,t1)
print('S:',sp.simplify(Xs.subs(a,0)),sp.simplify(Ys.subs(a,0)))
# T: s=0 -> cos a = d/(V t1) = 1/2 -> a=pi/3
aT=sp.pi/3; print('T:',sp.simplify(Xs.subs(a,aT)),sp.simplify(Ys.subs(a,aT)),' sin theta:',sp.simplify(sp.sin(b).subs(a,aT)))
# (4) 曲率半径 at alpha=0
dX=sp.diff(Xs,a); dY=sp.diff(Ys,a); ddX=sp.diff(Xs,a,2); ddY=sp.diff(Ys,a,2)
kap=sp.simplify(((dX*ddY-dY*ddX)/(dX**2+dY**2)**sp.Rational(3,2)).subs(a,0))
print('curvature radius at S:',sp.simplify(1/kap))
# 射線の逆延長の y 切片（一般の alpha）
yint=d*sp.tan(a)/sp.tan(b)
print('apparent y (alpha->0):',sp.limit(yint,a,0),'  at T:',sp.nsimplify(sp.simplify(yint.subs(a,aT))))
print('QT =',sp.sqrt(3*d**2+4*d**2),' vs R=5d/2')
# 数値：フェルマー（最短時間）で波面を求めパラメータ表示と比較
Vn,dn=1.0,1.0; tn=2.0
def tarr(x,y):
    f=lambda xb: np.hypot(xb,dn)/Vn+np.hypot(x-xb,y)/(Vn/2)
    r=minimize_scalar(f,bounds=(0,max(x,1e-9)) if x>0 else (-1,1),method='bounded',options={'xatol':1e-12}); return r.fun
Xf=sp.lambdify(a,Xs.subs({V:1,d:1})); Yf=sp.lambdify(a,Ys.subs({V:1,d:1}))
for al in [0.0,0.3,0.6,0.9,1.0]:
    x,y=Xf(al),Yf(al); print(f'alpha={al}: point ({x:.4f},{y:.4f}) arrival time {tarr(x,y):.6f} (should be 2)')

# 登録した答えとの照合（所要時間が最小の道筋から届く時刻を求めて波面を追う。屈折の法則と答えの式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
_leg=lambda X_,x_,y_,V_,d_: np.hypot(X_,d_)/V_+np.hypot(x_-X_,y_)/(V_/2)      # 境界の点 X_ を通って (x_,y_) へ行く時間
def _arr(x_,y_,V_,d_):                         # 領域Bの点に届く時刻（X_ を動かした最小）
    if x_==0: return min(_leg(X_,0,y_,V_,d_) for X_ in np.linspace(-d_,d_,2001))
    return minimize_scalar(lambda X_:_leg(X_,x_,y_,V_,d_),bounds=(0,x_),method='bounded',options={'xatol':1e-10*d_}).fun
_xT=lambda t_,V_,d_: brentq(lambda x_:np.hypot(x_,d_)/V_-t_,0,V_*t_,xtol=1e-14)  # 境界の上で、波が届く時刻が t_ になる点
_u=lambda t_,V_,d_: (_xT(t_*(1+1e-5),V_,d_)-_xT(t_*(1-1e-5),V_,d_))/(2e-5*t_)
def _ray(X_,V_,d_):                            # 境界の X_ で折れる射線が、深さ d_ までに横へ進む距離。X_ をずらしても時間が変わらない行き先を探す
    e=1e-4*d_; f=lambda w: _leg(X_+e,X_+w,-d_,V_,d_)-_leg(X_-e,X_+w,-d_,V_,d_)
    return brentq(f,0,5*d_,xtol=1e-14)
_sin=lambda X_,V_,d_: _ray(X_,V_,d_)/np.hypot(_ray(X_,V_,d_),d_)
_back=lambda X_,V_,d_: X_*d_/_ray(X_,V_,d_)    # 射線を逆に延ばして y 軸と交わる高さ
_ySf=lambda x_,V_,d_: brentq(lambda y_:_arr(x_,y_,V_,d_)-2*d_/V_,-d_,-1e-9*d_,xtol=1e-15)               # 時刻 2d/V の波面の y
_lim=lambda f,h: (64*f(h/4)-20*f(h/2)+f(h))/45  # h→0 の極限（h の2乗と4乗の項を消す）
_yQ=lambda V_,d_: _lim(lambda h:_back(h*d_,V_,d_),.2)
def _rad(V_,d_):                               # S の近くの波面の3点（±x と S）を通る円の半径
    g=lambda h:(lambda D:((h*d_)**2+D*D)/(2*D))(_ySf(h*d_,V_,d_)-_ySf(0,V_,d_)); return _lim(g,.2)
_a=lambda s:(s['V'],s['d']); _x2=lambda s:_xT(2*s['d']/s['V'],*_a(s))
_sets=[dict(V=1.7,d=.83,t=1.21,i=.62),dict(V=.59,d=1.37,t=3.9,i=1.13)]; assert all(s['t']>s['d']/s['V'] for s in _sets)
check(__file__, [('1','x_T',lambda s:_xT(s['t'],*_a(s))),('1','u（V, d, t で）',lambda s:_u(s['t'],*_a(s))),
                 ('1','u（V, i で）',lambda s:_u(s['d']/s['V']/np.cos(s['i']),*_a(s))),      # PT と法線の角が i になる時刻
                 ('2','sin(θ)',lambda s:_sin(s['d']*np.tan(s['i']),*_a(s))),
                 ('3','S の座標',(0,lambda s:_ySf(0,*_a(s)))),('3','T の座標',(_x2,0)),('3','sin(θ)',lambda s:_sin(_x2(s),*_a(s))),
                 ('4','y_Q',lambda s:_yQ(*_a(s))),('4','r',lambda s:_rad(*_a(s))),('5','y_T',lambda s:_back(_x2(s),*_a(s)))], vals=_sets)
_X=_xT(2.,1.,1.); _w=_ray(_X,1.,1.); _q,_r=_yQ(1.,1.),_rad(1.,1.); _QT=np.hypot(_X,_q)
_tex=[('3 i（度）',np.degrees(np.arctan(_X)),60,1e-6),('3 sin i',_X/np.hypot(_X,1),3**.5/2,1e-6),('5 cosθ',1/np.hypot(_w,1),13**.5/4,1e-6),('5 tanθ',_w,(3/13)**.5,1e-6),
      ('5 QT/d',_QT,7**.5,1e-6),('5 QT/d の近似値',_QT,2.65,.005/2.65),('5 y_T/d の近似値',_back(_X,1.,1.),3.6,.05/3.6),('4 QS/d',_q-_ySf(0,1.,1.),5/2,1e-6),('4 円の半径と比べる値',_r,5/2,1e-6)]
for _n,_p,_v,_e in _tex: assert abs(_p-_v)<=_e*_v,(_n,_p,_v)
assert _QT>_r+.1                               # T は円の外側
_xs=np.linspace(.2,1.0,9)*_X; _xs[-1]*=1-1e-6
_dv=[np.hypot(x_,_ySf(x_,1.,1.)-_q)-_r for x_ in _xs]; assert _dv[0]>0 and all(np.diff(_dv)>0)          # 波面は S から離れるほど円の外側へずれる
_bk=[_back(x_,1.,1.) for x_ in _xs]; assert _bk[0]>_q and all(np.diff(_bk)>0)                             # ななめの射線ほど見かけの波源が遠い
assert _u(2.,1.,1.)>1                          # 交点は波の速さより速い
print('丸める前：y_Q/d =',_q,' r/d =',_r,' y_T/d =',_back(_X,1.,1.),' QT/d =',_QT)
print('PHY-WAV-015：記述・解説の数値',len(_tex),'個と一致')
