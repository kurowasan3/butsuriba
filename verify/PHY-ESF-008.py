# K20102-1 検証：振動電場中で放された荷電粒子のドリフトと放出時刻
import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp

q, m, E0, T, w, t, t0 = sp.symbols('q m E_0 T omega t t_0', positive=True)

# ---- 方形波 ----
def Esq(tt, E0n, Tn):
    return E0n if (tt % Tn) < Tn/2 else -E0n

qn, mn, E0n, Tn = 1.0, 1.0, 1.0, 1.0
def drift_square(t0n):
    sol = solve_ivp(lambda tt, y: [y[1], qn*Esq(tt, E0n, Tn)/mn], [t0n, t0n+20*Tn], [0, 0],
                    max_step=Tn/2000, rtol=1e-9, atol=1e-12)
    return sol.y[0, -1]/(20*Tn), sol
for t0n in [0.0, 0.1, 0.25, 0.4, 0.6, 0.75, 0.9]:
    vd, _ = drift_square(t0n)
    if t0n < 0.5:
        th = qn*E0n/mn*(Tn/4 - t0n)
    else:
        th = qn*E0n/mn*(t0n - 3*Tn/4)
    print(f'square t0={t0n:.2f} drift sim={vd:+.5f} formula={th:+.5f}')
# t0=T/4 の往復範囲
_, sol = drift_square(0.25)
print('t0=T/4: y range', sol.y[0].min(), sol.y[0].max(), ' formula max', qn*E0n*Tn**2/(16*mn))

# ---- 正弦波 E = E0 cos(wt) ----
v = sp.integrate(q*E0/m*sp.cos(w*t), (t, t0, t))
print('v(t) =', sp.simplify(v))
vd = sp.simplify(v - sp.integrate(v, (t, 0, 2*sp.pi/w))*w/(2*sp.pi) + sp.integrate(v, (t, 0, 2*sp.pi/w))*w/(2*sp.pi))
# 平均速度（1周期平均）
vbar = sp.simplify(sp.integrate(v, (t, t0, t0+2*sp.pi/w))*w/(2*sp.pi))
print('drift =', vbar)
# 時間平均運動エネルギー
Kbar = sp.simplify(sp.integrate(m*v**2/2, (t, t0, t0+2*sp.pi/w))*w/(2*sp.pi))
Up = q**2*E0**2/(4*m*w**2)
print('Kbar/Up =', sp.simplify(Kbar/Up))
# ランダムな放出位相での平均ドリフトエネルギー
Kd = m*vbar**2/2
print('<Kd>/Up =', sp.simplify(sp.integrate(Kd, (t0, 0, 2*sp.pi/w))*w/(2*sp.pi)/Up))
# t0=0 での変位
y = sp.integrate(v.subs(t0, 0), (t, 0, t))
print('y(t) for t0=0:', sp.simplify(y))

# 数値: 正弦波
wn = 2*np.pi
for t0n in [0.0, 0.1, 0.25]:
    sol = solve_ivp(lambda tt, yy: [yy[1], qn*E0n*np.cos(wn*tt)/mn], [t0n, t0n+20], [0, 0], max_step=1e-3, rtol=1e-10, atol=1e-12)
    vdn = sol.y[0, -1]/20
    print(f'sine t0={t0n} drift sim {vdn:+.5f} formula {-qn*E0n/(mn*wn)*np.sin(wn*t0n):+.5f}  ymin {sol.y[0].min():+.4f}')
print('2qE0/(m w^2)=', 2*qn*E0n/(mn*wn**2))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_val=lambda x,s: float(x(s) if callable(x) and not hasattr(x,'subs') else sp.sympify(x).subs(s))   # 式か関数を、値の組 s で数にする
from scipy.optimize import brentq
_mk=lambda qv,mv,Ev,Tv,wv,tv,t0v: {q:qv,m:mv,E0:Ev,T:Tv,w:wv,t:tv,t0:t0v,'U_p':(qv*Ev/wv)**2/(4*mv)}
_S=[_mk(1.3,.7,2.1,1.9,2.3,3.7,.31), _mk(.6,1.7,3.4,.8,5.1,1.9,.47)]
def _sq(s,ta,n=1):      # 方形波：電場が一定の区間ごとに等加速度運動をつなぐ。ta から n 周期。変位と、y の最大・最小
    A,P=s[q]*s[E0]/s[m],s[T]; tt,y1,v1,hi,lo=ta,0.,0.,0.,0.; k_=int(np.floor(ta/(P/2)+1e-12))
    while tt<ta+n*P-1e-12:
        te=min((k_+1)*P/2,ta+n*P); a_=A if k_%2==0 else -A; h=te-tt
        c=[h]+([-v1/a_] if 0<-v1/a_<h else []); ys=[y1+v1*x+a_*x*x/2 for x in c]
        hi,lo=max([hi]+ys),min([lo]+ys); y1=ys[0]; v1+=a_*h; tt=te; k_+=1
    return y1,hi,lo
_dr=lambda s,ta: _sq(s,ta)[0]/s[T]                       # 1周期の平均速度＝1周期の変位÷T
def _zeros(s):                                          # 平均速度が 0 になる t0 を、[0,T) の走査で全部探す
    g=np.linspace(0,s[T],400,endpoint=False)+s[T]*1e-4; d=[_dr(s,x) for x in g]
    return [brentq(lambda x:_dr(s,x),g[i],g[i+1],xtol=1e-13) for i in range(399) if d[i]*d[i+1]<0]
_vt=sp.integrate(q*E0/m*sp.cos(w*t),(t,t0,t)); _per=2*sp.pi/w
_av=lambda F: sp.integrate(sp.expand(F),(t,t0,t0+_per))/_per
_vb=_av(_vt); _Kb=_av(m*_vt**2/2); _Kd=m*_vb**2/2
_gr=lambda s: np.linspace(0,2*np.pi/s[w],4001)          # 放す時刻の1周期の走査
_kd=lambda s: sp.lambdify(t0,_Kd.subs({k_:s[k_] for k_ in (q,m,E0,w)}),'numpy')(_gr(s))
# (1) は t0 が前半・後半の2通り。どちらも t0 の1次式になることを確かめ、範囲の中の2点で決めた直線を組の t0 の値まで延ばして比べる
_line=lambda x1,x2: (lambda s: (lambda a,b: a+(b-a)*(s[t0]/s[T]-x1)/(x2-x1))(_dr(s,x1*s[T]),_dr(s,x2*s[T])))
for _s in _S:
    for _z in np.linspace(.01,.99,25):
        _x=_z*_s[T]; _L=_line(.07,.43) if _z<.5 else _line(.56,.93)
        assert abs(_dr(_s,_x)-_L({**_s,t0:_x}))<1e-9 and abs(_sq(_s,_x,7)[0]/(7*_s[T])-_dr(_s,_x))<1e-9      # 7周期の平均も同じ
check(__file__, [('1','0≦t_0<T/2のとき',_line(.07,.43)), ('1','T/2≦t_0<Tのとき',_line(.56,.93)),
                 ('2','t_0 のすべて',[lambda s:_zeros(s)[0],lambda s:_zeros(s)[1]]),
                 ('2','y座標の最大値',lambda s:_sq(s,s[T]/4,5)[1]), ('2','y座標の最小値',lambda s:_sq(s,s[T]/4,5)[2]),
                 ('3','v(t)',_vt), ('3','ドリフト速度',_vb),
                 ('4','運動エネルギーの時間平均',_Kb), ('4','ドリフト運動のエネルギーの最大値',lambda s:_kd(s).max()),
                 ('5',1,sp.integrate(_Kd,(t0,0,_per))/_per)], vals=_S)
_ysol=lambda s: solve_ivp(lambda tt,y_:[y_[1],s[q]*s[E0]/s[m]*np.cos(s[w]*tt)],[0,6*np.pi/s[w]],[0,0],t_eval=np.linspace(0,6*np.pi/s[w],30001),rtol=1e-10,atol=1e-13).y[0]
_tex=[('3 y の上限',lambda s:_ysol(s).max(),2*q*E0/(m*w**2),_S), ('3 y の下限',lambda s:_ysol(s).min(),0,_S)]
for _n,_c,_f,_vs in _tex:
    for _s in _vs: assert abs(_val(_c,_s)-_val(_f,_s))<=1e-6*abs(_val(_f,_s))+1e-9, _n
for _s in _S:
    assert len(_zeros(_s))==2
    _g,_k=_gr(_s),_kd(_s); _e=np.abs(np.cos(_s[w]*_g))   # 放す瞬間の |E|/E0
    assert np.all(_e[_k<1e-9*_k.max()]>1-1e-6) and np.all(_k[_e>1-1e-12]<1e-9*_k.max())     # ドリフト 0 ⇔ |E| 最大
    assert np.all(_e[_k>_k.max()*(1-1e-9)]<1e-3) and np.all(_k[_e<1e-9]>_k.max()*(1-1e-9))  # ドリフト最大 ⇔ E=0
assert abs(drift_square(.1)[0]-_dr({**_S[0],q:1,m:1,E0:1,T:1},.1))<1e-4           # 元の数値積分とも合う
print('PHY-ESF-008：記述欄の式',len(_tex),'個と一致')
