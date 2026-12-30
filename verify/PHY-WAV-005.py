# M68-1: wave reflected (fixed end) from a receding wall; reflected wave equation, beat period
import sympy as sp, numpy as np
A,f,v,u,L,t,x,tr=sp.symbols('A f v u L t x t_r',positive=True)
lam=v/f
y1=A*sp.sin(2*sp.pi*(f*t-x/lam))
X=L+u*t
fp=f*(v-u)/(v+u)
y2=-A*sp.sin(2*sp.pi*(fp*(t+(x-L)/v)-f*L/v))
# boundary condition at moving wall: y1+y2=0 at x=X(t)
bc=sp.simplify(sp.expand_trig((y1+y2).subs(x,X)))
print("BC residual:",sp.simplify(sp.trigsimp(bc)))
# check numerically too
fn=sp.lambdify((A,f,v,u,L,t),(y1+y2).subs(x,X))
print("BC num max:",max(abs(fn(1,3.0,10.0,1.3,4.0,tt)) for tt in np.linspace(0,20,2001)))
# y2 is function of t+x/v only (left-moving)
print("left-moving:",sp.simplify(sp.diff(y2,t)-v*sp.diff(y2,x)))
# left side: y3 = A sin 2pi f (t + x/v); total envelope
y3=A*sp.sin(2*sp.pi*f*(t+x/v))
# phase difference expressed with retarded wall position
tau=t+x/v
trr=(tau-L/v)/(1+u/v)
Xr=L+u*trr
ph3=2*sp.pi*f*tau
ph2=2*sp.pi*(fp*(t+(x-L)/v)-f*L/v)+sp.pi   # y2 = A sin(ph2)
print("phase diff - (4 pi Xr/lam + pi):",sp.simplify(ph3-ph2-(4*sp.pi*Xr/lam-sp.pi)))
print("beat freq:",sp.simplify(f-fp),"  dXr/dt:",sp.simplify(sp.diff(Xr,t)))
# numeric envelope period check
Av,fv,vv,uv,Lv=1.0,50.0,10.0,0.5,3.0
ts=np.linspace(0,10,400001); xo=-1.0
Y=(sp.lambdify((t,),(y2+y3).subs({A:Av,f:fv,v:vv,u:uv,L:Lv,x:xo}),'numpy'))(ts)
# envelope via local max in windows of one period
win=int((1/fv)/(ts[1]-ts[0]))
env=np.array([abs(Y[i:i+win]).max() for i in range(0,len(Y)-win,win)])
te=ts[0:len(Y)-win:win][:len(env)]
from scipy.signal import hilbert
envh=np.abs(hilbert(Y)); sl=slice(20000,-20000)
e=envh[sl]; tt=ts[sl]
idx=[i for i in range(1,len(e)-1) if e[i]<e[i-1] and e[i]<=e[i+1] and e[i]<0.3]
mins=[tt[i] for i in idx]
print("numeric envelope period:",np.diff(mins).mean()," predicted (v+u)/(2fu):",(vv+uv)/(2*fv*uv)," quasi-static lam/(2u):",vv/fv/(2*uv))

# 登録した答えとの照合（波の山が O を出た時刻・R に当たる時刻・届く時刻を1つずつ追う。ドップラー効果やうなりの公式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
def _root(f,a_=-1e4,b_=1e4): return brentq(f,a_,b_,xtol=1e-13,rtol=1e-14)
def _tr(x_,t_,v_,u_,L_): return _root(lambda q:(L_+u_*q-x_)-v_*(t_-q))          # R で反射し、速さ v で左へ進んで x に時刻 t に着く
def _hit(e_,v_,u_,L_): return _root(lambda q:v_*(q-e_)-(L_+u_*q))                # O を時刻 e_ に出た波が R に追いつく時刻
def _emit(x_,t_,v_,u_,L_):                                                       # その反射波が O を出た時刻
    q=_tr(x_,t_,v_,u_,L_); return _root(lambda e_:v_*(q-e_)-(L_+u_*q))
def _amp(x_,t_,f_,v_,u_,L_,A_=1.):                                               # x<0 での合成波の振幅（符号つき）。2つの波を回転するベクトルとして足す
    d_=np.pi*f_*((t_+x_/v_)-_emit(x_,t_,v_,u_,L_)); assert abs(abs(1-np.exp(2j*d_))-2*abs(np.sin(d_)))<1e-9; return 2*A_*np.sin(d_)
def _gap(F,t0,T_):                             # F(t) の零点の間隔（|F| の周期）
    ts_=t0+T_*np.linspace(0,1,241); y_=[F(q) for q in ts_]; z=[_root(F,p,q) for p,q,c,d in zip(ts_,ts_[1:],y_,y_[1:]) if c*d<0]
    assert len(z)>=3 and np.ptp(np.diff(z))<1e-8; return z[1]-z[0]
_sets=[dict(v=3.4,u=.47,f=5.3,L=1.9,x=-.83,t=7.1),dict(v=1.7,u=.91,f=2.9,L=.67,x=.31,t=4.3)]
def _fp(s):                                    # 続けて出た2つの山が、同じ場所に届く時間の間隔から f'
    X_=lambda q:s['L']+s['u']*q; a_=[(lambda q:q+(X_(q)-s['x'])/s['v'])(_hit(n_/s['f'],s['v'],s['u'],s['L'])) for n_ in (40,41)]; return 1/(a_[1]-a_[0])
check(__file__, [('2','t_r',lambda s:_tr(s['x'],s['t'],s['v'],s['u'],s['L'])),('3',"f'",_fp)], vals=_sets)
_tex=[]                                        # 名前、計算、答え
for _s in _sets:
    _v,_u,_f,_L=[_s[k_] for k_ in 'vufL']; _A,_lam,_X=1.3,_v/_f,lambda q:_L+_u*q
    for _x,_t in ((.13,11.37),(.29,17.71),(-.77,13.19)):
        if _x>0: _tex.append(('1 y1',_A*np.sin(2*np.pi*_f*_root(lambda e_:_v*(_t-e_)-_x)),_A*np.sin(2*np.pi*(_f*_t-_x/_lam))))
        _tex.append(('2 y2',-_A*np.sin(2*np.pi*_f*_emit(_x,_t,_v,_u,_L)),-_A*np.sin(2*np.pi*((_v-_u)/(_v+_u)*(_f*_t+(_x-_L)/_lam)-_L/_lam))))
    _q=[_hit(n_/_f,_v,_u,_L) for n_ in (40,41)]; _c=[_X(q)-_v*(60/_f*9-q) for q in _q]        # 同じ時刻での2つの山の位置
    _tex.append(("3 λ'",_c[1]-_c[0],(_v+_u)/(_v-_u)*_lam))
    for _x in (-.4,-1.7): _tex.append(('4 T_b',_gap(lambda q:_amp(_x,q,_f,_v,_u,_L),9.,4*_v/(_u*_f)),(_v+_u)/(2*_u*_f)))
    _st=lambda l_:_amp(-.4,9.,_f,_v,0.,l_)       # 壁が位置 l_ に静止しているとき（時刻によらない）
    for _l in (.37,1.13): _tex.append(('5 静止壁の振幅',abs(_st(_l)),2*abs(np.sin(2*np.pi*_l/_lam))))
    _tex.append(('5 T_q',_gap(lambda q:_st(_X(q)),9.,4*_v/(_u*_f)),_v/(2*_u*_f)))
    _tex.append(('5 X(t_r) の速さ',_X(_tr(-.4,10.,_v,_u,_L))-_X(_tr(-.4,9.,_v,_u,_L)),_u*_v/(_v+_u)))
    for _t in np.linspace(9,14,23):              # (5) L→X(t_r) なら正しい振幅になり、X(t) のままではならない
        assert abs(abs(_st(_X(_tr(-.4,_t,_v,_u,_L))))-abs(_amp(-.4,_t,_f,_v,_u,_L)))<1e-8,_t
    assert max(abs(abs(_st(_X(_t)))-abs(_amp(-.4,_t,_f,_v,_u,_L))) for _t in np.linspace(9,14,23))>.3
for _n,_c,_a in _tex: assert abs(_c-_a)<=1e-6*max(abs(_a),1e-3),(_n,_c,_a)
assert abs(np.diff(mins).mean()-(vv+uv)/(2*fv*uv))<2e-3 and abs(np.diff(mins).mean()-vv/fv/(2*uv))>5e-3      # 上の合成波の数値（包絡線）も T_b の側
print('PHY-WAV-005：記述の式・数値',len(_tex),'個と一致')
