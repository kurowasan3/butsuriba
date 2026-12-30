# T20163-1: boat-borne "Michelson-Morley" for water waves
import sympy as sp, numpy as np
from scipy.optimize import brentq
d,V,u,f0,b,D=sp.symbols('d V u f0 beta D',positive=True)
tpar=d/(V-u)+d/(V+u); tperp=2*d/sp.sqrt(V**2-u**2)
print('t_par',sp.simplify(tpar))
# antiphase: f0*(tpar-tperp)=1/2 with D=d f0/V, beta=u/V
eq=2*D*(1/(1-b**2)-1/sp.sqrt(1-b**2))-sp.Rational(1,2)
s=sp.symbols('s',positive=True)
ss=sp.solve(sp.Eq(2*D*(s**2-s),sp.Rational(1,2)),s); print('s=',ss)
b2=sp.nsimplify(sp.expand(1-1/((2+sp.sqrt(5))/4)**2)); print('beta^2 (D=4)=',sp.simplify(b2),float(b2),' beta=',float(sp.sqrt(b2)))
print('check eq',float(eq.subs({D:4,b:sp.sqrt(b2)})))
# numeric geometry: water frame, boat at x=u t, plate1 line y=d (moving along itself), plate2 at x=u t + d
VV,uu,dd=1.0,0.33,1.0
# perpendicular arm: emitted at t=0 from origin, reflect at y=d at point (X,d); return to boat at time T: (uT,0)
def F(T): return 2*np.hypot(uu*T/2,dd)-VV*T
T1=brentq(F,0.1,100); print('num t_perp',T1,' th',2*dd/np.sqrt(VV**2-uu**2))
# emission angle from y axis: tan = (uT/2)/d
print('sin phi num',(uu*T1/2)/np.hypot(uu*T1/2,dd),' th',uu/VV)
# parallel arm
ta=brentq(lambda t: VV*t-(dd+uu*t),0,100); tb=brentq(lambda t: (dd+uu*ta)-VV*(t-ta)-uu*t,ta,100)
print('num t_par',tb,' th',2*dd*VV/(VV**2-uu**2))
# frequency: emission times t_e and t_e+dt arrive with same delay (translational invariance) -> f0. Check fixed front wall Doppler:
# wave emitted at t_e from x=u t_e toward wall at x=W (fixed): arrival back at boat
W=5.0
def arrive(te):
    xe=uu*te; tw=te+(W-xe)/VV
    return brentq(lambda t: (W-VV*(t-tw))-uu*t, tw, tw+100)
dt=1e-3; ratio=dt/(arrive(dt)-arrive(0)); print('fixed wall freq ratio num',ratio,' th',(VV+uu)/(VV-uu))

# 登録した答えとの照合（水の系で、波の山を1つずつ「出た時刻・場所」から追い、動く S に戻る時刻を求める。往復時間やドップラー効果の公式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def _side(te,V_,u_,d_):                        # 横の反射板1・岸（面 y=d）。(戻る時刻, 水に対する送り出しの向きの x 成分・y 成分)
    def go(T):                                 # 時刻 te に出て時刻 te+T の S へ届く最短の道のりと、反射点までの x のずれ
        f=lambda X:X/np.hypot(X,d_)-(u_*T-X)/np.hypot(u_*T-X,d_); X=brentq(f,-1e-9,u_*T+1e-9,xtol=1e-15); return np.hypot(X,d_)+np.hypot(u_*T-X,d_),X
    T=brentq(lambda T:go(T)[0]-V_*T,d_/V_,1e4*d_/V_,xtol=1e-15,rtol=1e-14); X=go(T)[1]; return te+T,X/np.hypot(X,d_),d_/np.hypot(X,d_)
def _front(te,V_,u_,x0,w_):                    # 前方の反射板（時刻 0 に x0、速さ w_ で動く。w_=u は反射板2、w_=0 は水に静止した壁）
    r1=brentq(lambda t:u_*te+V_*(t-te)-(x0+w_*t),te,te+1e5,xtol=1e-13,rtol=1e-15); xr=x0+w_*r1
    return brentq(lambda t:xr-V_*(t-r1)-u_*t,r1,r1+1e5,xtol=1e-13,rtol=1e-15)
def _freq(arr,f_):                             # 山を f_ の間隔で出し、戻る間隔から振動数を出す。間隔が一定かも見る
    a_=np.array([arr(n/f_) for n in range(9)]); q=np.diff(a_); assert np.ptp(q)<1e-8*q[0]; return 1/q.mean()
_sets=[dict(d=1.7,V=2.3,u=.9,f_0=3.1),dict(d=.63,V=1.4,u=1.05,f_0=7.7)]
_g=lambda s:(s['V'],s['u'],s['d'])
_f1=lambda s:_freq(lambda te:_side(te,*_g(s))[0],s['f_0']); _f2=lambda s:_freq(lambda te:_front(te,*_g(s),s['u']),s['f_0'])
_fw=lambda s:_freq(lambda te:_front(te,s['V'],s['u'],60*s['d'],0.),s['f_0'])       # 水に静止した前方の壁
_dph=lambda b_,D_=4.:D_*(_front(0.,1.,b_,1.,b_)-_side(0.,1.,b_,1.)[0])            # (4) f_0(t∥−t⊥)。V=d=1、D_=d f_0/V
_bb=np.linspace(.001,.95,951); _pp=np.array([_dph(b_) for b_ in _bb]); assert np.all(np.diff(_pp)>0) and _pp[0]<1e-4    # u=0 で同位相、単調に増える
_i=int(np.argmax(_pp[1:]>=.5)); _b=brentq(lambda b_:_dph(b_)-.5,_bb[_i],_bb[_i+1],xtol=1e-14)
assert abs(1+np.exp(2j*np.pi*_dph(_b)))<1e-9 and all(abs(1+np.exp(2j*np.pi*q))>1e-3 for q in _pp[:_i])                # 初めて打ち消し合う所
check(__file__, [('1','反射板2からの往復時間',lambda s:_front(0.,*_g(s),s['u'])),('2','反射板1からの往復時間',lambda s:_side(0.,*_g(s))[0]),('2','sin(φ)',lambda s:_side(0.,*_g(s))[1]),
                 ('3','反射板1からの反射波の振動数',_f1),('3','反射板2からの反射波の振動数',_f2),('4','V の何倍か',round(_b,2)),
                 ('5','うなりの振動数',lambda s:_fw(s)-_f1(s))], vals=_sets)
_tex=[('4 (u/V)^2',_b**2,64*np.sqrt(5)-143,1e-9),('4 (u/V)^2 の近似値',round(_b**2,3),.108,1e-9),('4 γ',1/np.sqrt(1-_b*_b),(2+np.sqrt(5))/4,1e-9),('4 参考：u≪V の差 du^2/V^3',_dph(1e-3,1.),1e-6,1e-4)]
for s in _sets:
    V_,u_,d_=_g(s); o_=_side(0.,V_,u_,d_); assert o_[1]>0 and o_[2]>0             # (2) 前方へ傾けて送り出す
    _tex+=[('2 道のりの式',(V_*o_[0])**2,(2*d_)**2+(u_*o_[0])**2,1e-9),('5 前方の壁からの振動数',_fw(s),s['f_0']*(V_+u_)/(V_-u_),1e-7)]
    te=np.arange(0,4000)/s['f_0']/400; x0=60*d_                                    # (5) うなりを、2つの反射波の和の強弱の回数からも数える
    a_=np.array([_front(q,V_,u_,x0,0.) for q in te[::200]]); b_=np.array([_side(q,V_,u_,d_)[0] for q in te[::200]])
    t0,t1=a_[0],a_[-1]; tt=np.linspace(t0,t1,200001); n1=np.interp(tt,a_,te[::200]*s['f_0']); n2=n1[0]+(tt-t0)*(te[200]-te[0])*s['f_0']/(b_[1]-b_[0])
    I_=np.cos(np.pi*(n1-n2)); m_=np.sum(np.sign(I_[1:])!=np.sign(I_[:-1])); assert abs(m_-(t1-t0)*2*u_*s['f_0']/(V_-u_))<=1
for _n,_p,_a,_e in _tex: assert abs(_p-_a)<=_e*abs(_a),(_n,_p,_a)
print('丸める前：(4) u/V =',_b,' (u/V)^2 =',_b**2)
print('PHY-WAV-012：記述・解説の式と数値',len(_tex),'個と一致')
