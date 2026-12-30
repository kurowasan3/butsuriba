# PHY-WAV-024 検証：平面波と円形波の山の交点（高い山）の運動
import sympy as sp
import numpy as np
from scipy.optimize import brentq
x,y,lam,v,t,c=sp.symbols('x y lambda v t c',positive=True)
# (1) r - y = c の曲線
r=sp.sqrt(x**2+y**2)
Y=sp.solve(sp.Eq(r-y,c),y); print('(1) y =',Y)
# (3) P(4λ,3λ) の速度: 陰関数微分
xs,ys,rs=sp.symbols('xs ys rs')
# x xdot + y ydot = r rdot, ydot=v, rdot=v
xd=sp.solve(sp.Eq(4*lam*sp.Symbol('xd')+3*lam*v,5*lam*v),sp.Symbol('xd'))[0]; print('(3) xdot =',xd,' speed',sp.sqrt(xd**2+v**2))
# 数値で確認：λ=1, v=1, 時刻 t における山の交点（n=2 の曲線上，P から出発）を直接解く
L,V=1.0,1.0
def crest_point(tt):
    # 平面波の山: y = 3 + V tt（P を通る山），円形波の山: r = 5 + V tt
    yy=3+V*tt; rr=5+V*tt
    return np.sqrt(rr**2-yy**2), yy
h=1e-6
for tt in [0,1,5,12]:
    (x1,y1),(x2,y2)=crest_point(tt-h),crest_point(tt+h)
    print(' t=',tt,' pos',crest_point(tt),' vel',((x2-x1)/(2*h),(y2-y1)/(2*h)))
# (4) xdot = v/4 となる時刻
tt=sp.symbols('tt',positive=True)
X=sp.sqrt(16*lam**2+4*lam*v*tt)
print('(4) t =',sp.solve(sp.Eq(sp.diff(X,tt),v/4),tt))
# (5) 頂点 (0,-λ) での誕生：t=τ 後の x
tau=sp.symbols('tau',positive=True)
yy=-lam+v*tau; rr=lam+v*tau
print('(5) x =',sp.simplify(sp.sqrt(rr**2-yy**2)))
# (2) 負の y 軸と x 軸上の同位相点・逆位相点を波形で数値確認
T=1.0
def z(xx,yy,tt): 
    rr=np.hypot(xx,yy); return np.cos(2*np.pi*(tt/T-rr/L))+np.cos(2*np.pi*(tt/T-yy/L))
ts=np.linspace(0,1,201)
for yy in [-0.5,-1.0,-0.25,-0.75]:
    print(' y=',yy,' max|z| =',np.abs([z(0,yy,tt) for tt in ts]).max())
for xx in [1.0,2.0,0.5]:
    print(' x=',xx,' max|z| =',np.abs([z(xx,0,tt) for tt in ts]).max())

# 登録した答えとの照合（問題文の z1・z2 が同時に山になる点を連立で解いて追い、軸の上は時間を動かした振幅を走査する。答えの式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import fsolve, minimize_scalar
_cur=lambda x_,c_: brentq(lambda y_:np.hypot(x_,y_)-y_-c_,-c_,(x_*x_+c_*c_)/c_+1,xtol=1e-15)                # r-y=c_ をみたす y
_top=lambda c_: minimize_scalar(lambda x_:_cur(x_,c_),bounds=(-3*c_,2*c_),method='bounded',options={'xatol':1e-10})   # 曲線のいちばん低い点
# 以下は λ=T=a=1（v=1）。長さは λ、時間は T、速さは v の何倍か
_p1=lambda x_,y_,t_: t_-np.hypot(x_,y_); _p2=lambda x_,y_,t_: t_-y_           # 位相（回）。整数なら山
def _hi(t_,x0,y0,t0=0.):                       # t0 に (x0,y0) にあった高い山の、t_ での位置（同じ番号の山どうしの交点）
    a_,b_=round(_p1(x0,y0,t0)),round(_p2(x0,y0,t0)); assert abs(_p1(x0,y0,t0)-a_)+abs(_p2(x0,y0,t0)-b_)<1e-12
    s_,_,ok,_=fsolve(lambda q:[_p1(*q,t_)-a_,_p2(*q,t_)-b_],[x0+.5*(t_-t0),y0+t_-t0],xtol=1e-14,full_output=1); assert ok==1 or np.abs(s_).max()<1e3; return s_
_vel=lambda t_,h_=1e-4: (_hi(t_+h_,4.,3.)-_hi(t_-h_,4.,3.))/(2*h_)
_v0=_vel(0.); _t4=brentq(lambda t_:_vel(t_)[0]-.25,0,40,xtol=1e-10); _P4=_hi(_t4,4.,3.)
_tt=np.linspace(0,1,41)[:-1]; _amp=lambda x_,y_: np.abs(np.cos(2*np.pi*_p1(x_,y_,_tt))+np.cos(2*np.pi*_p2(x_,y_,_tt))).max()
_gr=np.arange(1,2001)/400                      # 原点を除き 5λ まで、λ/400 きざみ
_node=[g for g in _gr if _amp(0,-g)<1e-9]; _same=[g for g in _gr if _amp(g,0)>2-1e-9 and _amp(-g,0)>2-1e-9]
assert np.allclose(_node,[(2*k+1)/4 for k in range(10)]) and np.allclose(_same,range(1,6))                  # 抜けも余りも無い
assert not [g for g in np.arange(.00125,5,.0025) if _amp(0,-g)<1e-3]                                        # 走査の点の間にも、ほかの節は無い
_yv=_top(2.); _ver=(_yv.x,_yv.fun)
_born=[t_ for t_ in np.arange(-200,301)/100 if np.cos(2*np.pi*_p1(0,_ver[1],t_))+np.cos(2*np.pi*_p2(0,_ver[1],t_))>2-1e-9]; assert np.allclose(_born,range(-2,4))   # 頂点が高い山になる時刻
def _on(t_,X_=4.3):                             # 曲線 r-y=2λ の |x|<X_ にある高い山の x（位相が整数を横切る所をすべて拾う）
    xs_=np.linspace(0,X_,4001); f=[_p2(x_,_cur(x_,2.),t_) for x_ in xs_]
    r_=[brentq(lambda x_:_p2(x_,_cur(x_,2.),t_)-round((p_+q_)/2),u_,w_,xtol=1e-13) for u_,w_,p_,q_ in zip(xs_,xs_[1:],f,f[1:]) if np.floor(p_)!=np.floor(q_)]
    return sorted([-x_ for x_ in r_]+r_)
_taus=(.01,.04,.16); _gap=[]
for t_ in _taus:
    n_=_on(1+t_); assert len(n_)==len(_on(1-t_))+2              # kT をはさんで高い山が2つ増える
    _gap.append(2*min(x_ for x_ in n_ if x_>0))
_co=[g/np.sqrt(t_) for g,t_ in zip(_gap,_taus)]; assert np.ptp(_co)<1e-6          # 距離は √τ に比例
_sp=[np.hypot((_on(1+t_*1.001,.5)[-1]-_on(1+t_*.999,.5)[-1])/(.002*t_),1) for t_ in (1e-2,1e-3,1e-4)]; assert _sp[0]>9 and _sp[1]>3*_sp[0] and _sp[2]>3*_sp[1]   # 直後ほど速い（限りなく大きい）
_sets=[dict(x=1.7,n=2,a=1.,**{'lambda':.83}),dict(x=5.3,n=3,a=1.,**{'lambda':1.29})]
check(__file__, [('1','y',lambda s:_cur(s['x'],s['n']*s['lambda'])),('5','頂点の座標',(0,lambda s:_top(2*s['lambda']).fun))], vals=_sets)
assert abs(_ver[0])<1e-6
for c_ in (1.,2.,3.):                          # 焦点 O・準線 y=-nλ：O までの距離と準線までの距離が等しい。上に開く
    assert all(abs(np.hypot(x_,_cur(x_,c_))-(_cur(x_,c_)+c_))<1e-9 for x_ in (-4.,.3,2.,6.)) and _cur(5.,c_)>_cur(2.,c_)>_cur(0.,c_)
_tex=[('1 頂点の y（n=1）',-_top(1.).fun,1/2),('1 頂点の y（n=3）',-_top(3.).fun,3/2),('2 最初の節',_node[0],1/4),('2 節の間隔',_node[1]-_node[0],1/2),('2 x 軸の同位相の間隔',_same[1]-_same[0],1),
      ('3 速度の x 成分',_v0[0],1/2),('3 速度の y 成分',_v0[1],1),('3 速さ',np.hypot(*_v0),5**.5/2),('4 時刻',_t4,12),('4 そのときの x',_P4[0],8),
      ('5 現れる時刻の間隔',_born[3]-_born[2],1),('5 距離/√(λvτ)',_co[0],4)]
for _n,_p,_v in _tex: assert abs(_p-_v)<=1e-6*_v,(_n,_p,_v)
print('丸める前：速度 =',_v0,' 時刻 =',_t4,' 頂点 =',_ver,' 距離/√(λvτ) =',_co,' 直後の速さ =',_sp)
print('PHY-WAV-024：記述の数値',len(_tex),'個と一致')
