# S0611-1: light in an accelerating box, engine cut-off, clock lag; numeric crest tracking in inertial frame S
import numpy as np, sympy as sp
from scipy.optimize import brentq
c=1.0; h=1.0; a=2e-4; T=30.0; f0=200.0
def v(t): return 0.0 if t<0 else (a*t if t<T else a*T)
def y(t):  # floor position
    if t<0: return 0.0
    if t<T: return 0.5*a*t*t
    return 0.5*a*T*T + a*T*(t-T)
def t_recv(te):
    ye=y(te)
    return brentq(lambda tr: ye + c*(tr-te) - (y(tr)+h), te, te+10*h/c)
# crests emitted at A at times k/f0 (source frequency f0 in S; nonrelativistic)
tes=np.arange(-5.0, T+5.0, 1/f0)
trs=np.array([t_recv(te) for te in tes])
fB=(1/f0)/np.diff(trs)*f0  # received frequency
tm=0.5*(trs[1:]+trs[:-1])
def model(tr):
    if tr<0: return 1
    if tr<h/c: return 1-a*tr/c
    if tr<T: return 1-a*h/c**2
    if tr<T+h/c: return 1-a*(T+h/c-tr)/c
    return 1
err=max(abs(fB[i]/f0-model(tm[i])) for i in range(len(tm)))
print("max |fB/f0 - trapezoid model| =",err," (shift size a h/c^2 =",a*h/c**2,")")
# plateau value
mid=np.argmin(abs(tm-T/2)); print("plateau fB/f0-1 =",fB[mid]/f0-1," model -ah/c^2 =",-a*h/c**2)
# clock lag: lag = tr - te (B reads A's clock te at its time tr)
print("lag before:",trs[0]-tes[0]," lag after:",trs[-1]-tes[-1]," increase:",(trs[-1]-tes[-1])-(trs[0]-tes[0])," model a h T/c^2 =",a*h*T/c**2)
# exact lag after: h/(c-aT)
print("exact h/(c-aT)-h/c =",h/(c-a*T)-h/c)
# symbolic first-order check of free-fall cancellation in Earth frame
g,hh,cc=sp.symbols('g h c',positive=True)
expr=(1-g*hh/cc**2)*(1+(g*hh/cc)/cc)
print(sp.series(expr.subs(g,sp.Symbol('e')*g),sp.Symbol('e'),0,2))

# 登録した答えとの照合（光の山を1つずつ追い，加速度を ε 倍したときの ε の1次の係数を数値で出す）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def _y(t,a_,T_): return 0. if t<0 else a_*t*t/2 if t<T_ else a_*T_*(t-T_/2)     # 箱の床の位置
def _te(tr,a_,h_,c_,T_):                                                        # tr に B へ届く光が A を出た時刻
    return brentq(lambda t:_y(t,a_,T_)+c_*(tr-t)-_y(tr,a_,T_)-h_,tr-9*h_/c_,tr,xtol=1e-15,rtol=1e-15)
def _fr(tr,*p): d=1e-3*p[1]/p[2]; return (_te(tr+d,*p)-_te(tr-d,*p))/(2*d)      # f_B/f0 ＝ A が出した時間÷B が受けた時間
def _lin(fn,a_,e=1e-4):                                                                # fn(εa) の ε の1次の係数（ε² の項は消す）
    z=fn(0.); return 2*(fn(e*a_)-z)/e-(fn(2*e*a_)-z)/(2*e)
def _ds(tr,a_,h_,c_,T_): return _lin(lambda b:_fr(tr,b,h_,c_,T_),a_)            # f_B/f0 の1からのずれ（1次）
_mid=lambda s,b: _ds(s['T']/2,b,s['h'],s['c'],s['T'])                           # 加速がずっと続いているとき
_del=lambda s: s['h']/s['c']+_lin(lambda b:(lambda r:r-_te(r,b,s['h'],s['c'],s['T']))(s['T']+3*s['h']/s['c']),s['a'])   # B が見る A の時計の遅れ
def _pho(s):                                                                    # 別の道筋：光子（質量 hf/c² 相当）が高さ dy 上がるごとに f が g f dy/c² 減る
    n=2000; q=lambda b:(1-b*s['h']/n/s['c']**2)**n; return _lin(q,s['g'])
_sets=[dict(a=.31,g=.43,h=1.3,c=2.1,T=7.7,f0=1.9),dict(a=.17,g=.26,h=.71,c=1.4,T=9.1,f0=.83)]
for _s in _sets: assert abs(_mid(_s,_s['g'])/_pho(_s)-1)<1e-5                    # (5) 等価原理と光子のエネルギーが一致
check(__file__, [('2','f_B/f_0',lambda s:1+_mid(s,s['a'])),('4','遅れ',_del),('5','f_B',lambda s:(1+_mid(s,s['g']))*s['f0']),
                 ('6','f_B',lambda s:(1+_mid(s,s['g'])+_mid(s,-s['g']))*s['f0'])], vals=_sets, tol=1e-6)   # (6) 重力のずれ＋落下（加速度 −g）する A，B のドップラー効果
_tex=[]
for _s in _sets:
    _a,_h,_c,_T=[_s[k] for k in ('a','h','c','T')]; _d=_h/_c
    _b=.2*_c/_T; _r=_T+.4*_d; _e=_te(_r,_b,_h,_c,_T); _ve,_vr=_b*_e,_b*_T        # (1) 近似しない式（最後の速さ 0.2c でも成り立つ）
    _tex+=[('1 f_B/f0',_fr(_r,_b,_h,_c,_T),(_c-_vr)/(_c-_ve),1e-6)]
    _tex+=[('1 近似',_ds(_r,_a,_h,_c,_T),-(_a*_T-_a*(_r-_d))/_c,5e-5),('2 ずれ',_mid(_s,_a),-_a*_h/_c**2,5e-5),('4 増えた遅れ',_del(_s)-_d,_a*_h*_T/_c**2,5e-5)]   # 残りは ε² 程度
    _tex+=[('3 前',1+_ds(-.3*_d,_a,_h,_c,_T),1,1e-6),('3 後',1+_ds(_T+1.05*_d,_a,_h,_c,_T),1,1e-6)]
    for _k in (.05,.5,.95):                                                     # (3) 折れ目 0，h/c，T，T+h/c のすぐ内側まで
        _tex+=[('3 下がる',_ds(_k*_d,_a,_h,_c,_T),-_a*_k*_d/_c,5e-5),('3 底',_ds(_d+_k*(_T-_d),_a,_h,_c,_T),-_a*_h/_c**2,5e-5),('3 戻る',_ds(_T+_k*_d,_a,_h,_c,_T),-_a/_c*(_T+_d-(_T+_k*_d)),5e-5)]
    _q=np.linspace(-_d,_T+2*_d,801); _z=[_ds(x,_a,_h,_c,_T) for x in _q]          # グラフの面積＝増えた遅れ
    assert abs(-np.sum(np.add(_z[1:],_z[:-1]))/2*(_q[1]-_q[0])/(_del(_s)-_d)-1)<1e-3
assert err<2*(a*T/c)*(a*h/c**2) and abs((trs[-1]-tes[-1])-(trs[0]-tes[0])-a*h*T/c**2)<2*(a*T/c)*a*h*T/c**2   # 上の山の追跡とのずれは2次
for _n,_p,_v,_t in _tex: assert abs(_p-_v)<=_t*abs(_v),(_n,_p,_v)
print('PHY-GRV-022：記述の式',len(_tex),'個と一致')
