# P50-1: three slits, middle slit with phase plate phi (and amplitude k)
import sympy as sp, numpy as np
de,ph,k=sp.symbols('delta phi k',real=True)
amp=sp.exp(sp.I*de)+sp.exp(-sp.I*de)+k*sp.exp(-sp.I*ph)
I=sp.simplify(sp.expand(amp*sp.conjugate(amp)).rewrite(sp.cos))
print('I =',sp.simplify(sp.expand_trig(I)))
I1=sp.simplify(I.subs(k,1))
print('k=1 :',sp.simplify(I1))
for p in [0,sp.pi/2,sp.pi]:
    f=sp.lambdify(de,I1.subs(ph,p)); xs=np.linspace(-2*np.pi,2*np.pi,400001); y=f(xs)
    # local maxima
    m=(y[1:-1]>y[:-2])&(y[1:-1]>=y[2:]); 
    print('phi=',p,' maxima delta/pi:',np.round(xs[1:-1][m]/np.pi,4),' values',np.round(y[1:-1][m],4),' min',round(y.min(),4))
# can center be dark with k=1? |2+e^{-i phi}|>=1
print('min over phi of I(0) k=1:', sp.minimum(I1.subs(de,0),ph,sp.Interval(0,2*sp.pi)))
I2=sp.simplify(I.subs({k:2,ph:sp.pi})); print('k=2,phi=pi:',sp.factor(sp.simplify(I2)))
print('zeros:',sp.solveset(sp.Eq(I2,0),de,sp.Interval(-2*sp.pi,2*sp.pi)))
print('max:', sp.maximum(I2,de,sp.Interval(0,2*sp.pi)))
# thickness: phi = 2pi(n-1)t/lambda
n,t,lam=sp.symbols('n t lambda',positive=True)
print('t for pi/2:',sp.solve(sp.Eq(2*sp.pi*(n-1)*t/lam,sp.pi/2),t),' t for pi:',sp.solve(sp.Eq(2*sp.pi*(n-1)*t/lam,sp.pi),t))
# exact geometry check for phi=pi/2: equal maxima spacing lambda L/(2a)
lv,a,Lv=500e-9,0.2e-3,2.0
x=np.linspace(-2e-2,2e-2,400001)
def r(y): return np.hypot(Lv,x-y)
A=np.exp(2j*np.pi*r(a)/lv)+np.exp(2j*np.pi*r(-a)/lv)+np.exp(2j*np.pi*(r(0)/lv+0.25))
Iv=np.abs(A)**2; m=(Iv[1:-1]>Iv[:-2])&(Iv[1:-1]>=Iv[2:]); pk=x[1:-1][m]
print('exact geom phi=pi/2: peak spacing',np.diff(pk)[:4],'expected',lv*Lv/(2*a),' peak vals',np.round(Iv[1:-1][m][:4],3),' min',round(Iv.min(),3))
# far-field check: a^2/(lambda L) small -> maxima equal
for Lv in [2.0,200.0]:
    x=np.linspace(-2e-2*Lv/2,2e-2*Lv/2,400001)
    def r(y): return np.hypot(Lv,x-y)
    A=np.exp(2j*np.pi*r(a)/lv)+np.exp(2j*np.pi*r(-a)/lv)+np.exp(2j*np.pi*(r(0)/lv+0.25))
    Iv=np.abs(A)**2; m=(Iv[1:-1]>Iv[:-2])&(Iv[1:-1]>=Iv[2:])
    print('L=',Lv,'a^2/(lam L)=',a**2/(lv*Lv),' peak vals',np.round(Iv[1:-1][m][:4],3))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_A,_a,_l,_x=sp.symbols('A a l x',positive=True)
_phi=sp.simplify(2*sp.pi*n*t/lam-2*sp.pi*t/lam)                # 膜の中の位相の進み−同じ厚さの空気
_dl=2*sp.pi*_a*_x/(lam*_l)
_tof=lambda p_: sp.solve(sp.Eq(_phi,p_),t)[0]
_I0=sp.simplify(sp.expand(_A**2*amp.subs(k,1)*sp.conjugate(amp.subs(k,1))).rewrite(sp.cos))
# (2) φ を 0〜π で走査し、すべての極大の強さがそろう φ を探す
_f=lambda D_,p_,k_=1.: np.abs(np.exp(1j*D_)+np.exp(-1j*D_)+k_*np.exp(-1j*p_))**2
_dg=np.linspace(-.3,4*np.pi-.3,40001)
def _mx(p_,k_=1.):
    y_=_f(_dg,p_,k_); i_=np.where((y_[1:-1]>y_[:-2])&(y_[1:-1]>=y_[2:]))[0]+1; return _dg[i_],y_[i_],y_.min()
_gap=lambda p_: np.ptp(_mx(p_)[1])
_ps=np.linspace(0,np.pi,181); _gp=np.array([_gap(p_) for p_ in _ps]); _i=int(np.argmax(_gp<1e-4)); assert (_gp<1e-4).sum()==1 and abs(_ps[_i]-np.pi/2)<1e-9
_p2=min([q for q in sp.solve(sp.Eq(I1.subs(de,0),I1.subs(de,sp.pi)),ph) if q>0],key=float)       # 0 と π の極大が等しい最小の φ
assert abs(float(_p2)-_ps[_i])<1e-9
_dd,_vv,_mi=_mx(float(_p2)); _step=sp.nsimplify(round(float(np.diff(_dd).mean())/np.pi,3))*sp.pi; assert np.allclose(np.diff(_dd),float(_step),atol=1e-3)
_gapx=sp.solve(sp.Eq(_dl,_step),_x)[0]
_rt=[sp.maximum(I1.subs(ph,_p2),de,sp.Interval(0,2*sp.pi)),sp.minimum(I1.subs(ph,_p2),de,sp.Interval(0,2*sp.pi))]
# (3) O の強さ：φ で最小になる値と、最小の φ
_o=I1.subs(de,0); _mino=sp.minimum(_o,ph,sp.Interval(0,2*sp.pi)); _p3=min(sp.solveset(sp.Eq(_o,_mino),ph,sp.Interval(0,2*sp.pi)),key=float)
# (4) O を暗点に
_k=sp.solve(sp.Eq(amp.subs({de:0,ph:_p3}),0),k); assert len(_k)==1; _I4=I.subs({k:_k[0],ph:_p3})
_m4=sp.maximum(_I4,de,sp.Interval(0,2*sp.pi))/sp.maximum(I1.subs(ph,0),de,sp.Interval(0,2*sp.pi))
check(__file__, [('1','φ',_phi), ('1','振幅の2乗',_I0), ('2','t',_tof(_p2)), ('2','明線の間隔',_gapx), ('2','強さの比',_rt),
                 ('3',1,_mino/_o.subs(ph,0)), ('3','t',_tof(_p3)), ('4','k',_k[0]), ('4',2,_m4)],
      vals=[{n:1.47,t:.83,lam:.59,_A:1.3,de:.71,ph:1.9,_a:.21,_l:2.3},{n:1.62,t:1.7,lam:.47,_A:.6,de:2.6,ph:.44,_a:.13,_l:1.7}])
assert np.allclose(_rt,[_vv.max(),_mi],atol=1e-4)
# 暗線の位置：δ を走査して強さ 0 になる点をすべて拾い、x に直す
_g=np.linspace(-7*np.pi,7*np.pi,1400001); _y=_f(_g,float(_p3),float(_k[0])); _z=_g[1:-1][(_y[1:-1]<_y[:-2])&(_y[1:-1]<=_y[2:])&(_y[1:-1]<1e-6)]
_xs=[float(sp.solve(sp.Eq(2*sp.pi*.21*_X_/(.59*2.3),float(q)),_X_)[0]) for _X_ in [sp.Symbol('X')] for q in _z]
assert np.allclose(_xs,[j*.59*2.3/.21 for j in range(-3,4)],atol=1e-3)
# 厳密な経路（L=200 m、a^2/(λL) が小さい）：明線の間隔と強さ
_xq,_Iq=x[::200],Iv[::200]; _mq=(_Iq[1:-1]>_Iq[:-2])&(_Iq[1:-1]>=_Iq[2:])           # 山の頂上の丸め誤差を拾わないように間引く（刻み 2 mm）
_pk=_xq[1:-1][_mq]; print('L=200 m の明線の間隔',np.ptp(_pk)/(len(_pk)-1),' 式',lv*Lv/(2*a))
assert len(_pk)>10 and np.allclose(np.diff(_pk),lv*Lv/(2*a),atol=4.1e-3) and np.allclose(_Iq[1:-1][_mq],5,atol=.02)
