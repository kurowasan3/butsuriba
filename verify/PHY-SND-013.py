# J082-1: source moving parallel to wall toward observer; direct and reflected (image source) Doppler; current position
import numpy as np, sympy as sp
from scipy.optimize import brentq
V=340.; u=40.; f0=500.; h=30.
X0=400.  # source x at t=0, moves toward O at x=0: xs(t)=X0-u t, on line y=0; wall y=h; image line y=2h
xs=lambda t: X0-u*t
def emit_time(t,yimg):
    g=lambda te: V*(t-te)-np.hypot(xs(te),yimg)
    return brentq(g,-100,t)
def freq(t,yimg,dt=1e-5):
    return f0*(emit_time(t+dt,yimg)-emit_time(t-dt,yimg))/(2*dt)
t=5.0
fd=freq(t,0.0); fr=freq(t,2*h)
te=emit_time(t,2*h); th=np.arctan2(2*h,xs(te))
print('direct',fd,' formula',V*f0/(V-u))
print('reflected',fr,' formula',V*f0/(V-u*np.cos(th)),' theta deg',np.degrees(th))
# inverse
u_inv=V*(fd-fr)/(fd-fr*np.cos(th)); f0_inv=fd*(V-u_inv)/V
print('u_inv',u_inv,' f0_inv',f0_inv)
print('x_now',xs(t),' formula',2*h*(V*np.cos(th)-u)/(V*np.sin(th)))
# reflected freq = f0 when arriving from theta=90deg: find t
tt=brentq(lambda T: freq(T,2*h)-f0, 5, 30)
print('reflected=f0 at t',tt,' source position',xs(tt),' formula -2hu/V',-2*h*u/V, ' angle',np.degrees(np.arctan2(2*h,xs(emit_time(tt,2*h)))))
# symbolic simplification of u
f1,f2,c,Vs=sp.symbols('f1 f2 c V',positive=True); us,F0=sp.symbols('u F0',positive=True)
sol=sp.solve([sp.Eq(f1,Vs*F0/(Vs-us)),sp.Eq(f2,Vs*F0/(Vs-us*c))],[us,F0],dict=True); print(sol)
# time difference of emission (direct minus reflected)
dtn=emit_time(t,0.0)-emit_time(t,2*h); print('t1-t2 numeric',dtn,' formula',2*h*(1-np.cos(th))/((V-u)*np.sin(th)))

# 登録した答えとの照合（鏡像を使わず、壁で反射する最短の経路を直接探し、波が出た時刻と届いた時刻を追う）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import minimize_scalar
def _way(x,h_):                                       # S が x にあるとき、壁の点 w を通って O に届く最短の道のりと、届く方向（ℓ となす角、0〜π）
    F=lambda w:np.hypot(w,h_)+np.hypot(x-w,h_); w=minimize_scalar(F,bounds=(min(0,x)-h_,max(0,x)+h_),method='bounded',options=dict(xatol=1e-11)).x
    return F(w),np.arctan2(h_,w)
def _rec(q):                                          # S は時刻0に x2（反射音が角 θ で届く位置）を通り、x=x2−ut で動く
    V_,u_,h_,F0_=q['V'],q['u'],q['h'],q['f_0']
    x2=brentq(lambda x:_way(x,h_)[1]-q['θ'],1e-3*h_,1e3*h_,xtol=1e-12); X=lambda e:x2-u_*e
    aR=lambda e:e+_way(X(e),h_)[0]/V_; aD=lambda e:e+abs(X(e))/V_                            # 時刻 e に出た音（反射音・直接音）が届く時刻
    fq=lambda A,e,d=1e-4*h_/V_:F0_*2*d/(A(e+d)-A(e-d))                                       # 出た波の数÷届くのにかかった時間
    t_=aR(0.); e1=brentq(lambda e:aD(e)-t_,-1e3*h_/V_,x2/u_)                                 # 反射音と同時に届く直接音が出た時刻
    es=np.linspace(0,3*x2/u_,300); fs_=np.array([fq(aR,e) for e in es]); assert (np.diff(fs_)<1e-6*F0_).all()  # 反射音の振動数は下がり続ける
    z=[i for i in range(299) if (fs_[i]-F0_)*(fs_[i+1]-F0_)<0]; assert len(z)==1
    e4=brentq(lambda e:fq(aR,e)-F0_,es[z[0]],es[z[0]+1],xtol=1e-14)
    return dict(f1=fq(aD,e1),f2=fq(aR,0.),x1=X(e1),xS=X(t_),dt=e1,x4=X(aR(e4)),th4=_way(X(e4),h_)[1])
_sets=[dict(V=340.,u=41.,h=17.,θ=.83,f_0=510.),dict(V=1.7,u=.53,h=.71,θ=1.07,f_0=2.9)]; _R=[_rec(q) for q in _sets]
for q,R in zip(_sets,_R):
    q.update(f_1=R['f1'],f_2=R['f2'])                 # (2) は、作った f1、f2 から元の u、f0 に戻るかで比べる
    assert R['x1']>0 and R['xS']>0 and R['dt']>0      # S は近づいていて、反射音の方が早く出た
    assert R['x4']<0 and abs(R['th4']-np.pi/2)<1e-5   # (4) ℓ に垂直な方向、S は O を通り過ぎている
    _u=np.linspace(0,.999*q['V'],4000)[1:]   # (2) の f1/f2 を与える u は1つだけ（u を走査。f は O へ向かう速度成分だけ波長が縮むことから）
    _g=(q['V']-_u*np.cos(q['θ']))/(q['V']-_u)-R['f1']/R['f2']; assert np.sum(_g[1:]*_g[:-1]<0)==1
_at=lambda k:lambda s_:next(R[k] for q,R in zip(_sets,_R) if q is s_)
check(__file__,[('1','f_1',_at('f1')),('1','f_2',_at('f2')),('2','u',lambda s_:s_['u']),('2','f_0',lambda s_:s_['f_0']),('3','O からの距離',_at('xS')),
                ('3','音を出した時刻の差',_at('dt')),('4','O からの距離',lambda s_:-_at('x4')(s_))],vals=_sets)
# 記述：S′ の位置。最短の道のりと届く方向が、x が同じで ℓ から 2h の点からまっすぐ届く音と同じ
_tex=[('1 S′ と ℓ の距離',_way(x_,h_)[0]*np.sin(_way(x_,h_)[1]),2*h_,1e-6) for x_,h_ in [(1.3,.7),(4.1,2.3),(-.9,1.1)]]
_tex+=[('1 S′ の ℓ 方向の位置',_way(x_,h_)[0]*np.cos(_way(x_,h_)[1]),x_,1e-6) for x_,h_ in [(1.3,.7),(4.1,2.3),(-.9,1.1)]]
for _m,_c,_a,_e in _tex: assert abs(_c-_a)<=_e*abs(_a),(_m,_c,_a)                             # 名前、計算、答え、ずれの範囲
print('記述の式',len(_tex),'個と一致',[{k:float(v) for k,v in R.items()} for R in _R])
