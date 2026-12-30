# T20243-1 掃引音（三角波状の周波数変調）による距離と速さの測定
import numpy as np, sympy as sp
f,Vs,us=sp.symbols('f V u',positive=True)
fr=f*(Vs+us)/(Vs-us)
print('(2) exact', fr, ' series', sp.series(fr,us,0,2))
V=340.0; fc=40.0e3; Df=2.0e3; T=0.10; kap=Df/T
def fs(t):
    ph=np.mod(t,2*T)
    return np.where(ph<T, fc-Df/2+kap*ph, fc+Df/2-kap*(ph-T))
def te_of(t,L,u,t0):
    # 目標位置 x(t')=L-u(t'-t0)。時刻 t に O に戻る反射波の反射時刻 tm と発射時刻 te
    tm=(t-(L+u*t0)/V)/(1-u/V)
    return tm-(L-u*(tm-t0))/V
def beat_at(L,u,t):
    h=1e-7; te=te_of(t,L,u,t); dte=(te_of(t+h,L,u,t)-te_of(t-h,L,u,t))/(2*h)
    return abs(float(fs(t))-float(fs(te))*dte)
def approx(L,u): kt=kap*2*L/V; D=2*u*fc/V; return abs(kt-D),kt+D
for L in [1.70,1.445]:
    ex=(beat_at(L,0.51,0.05),beat_at(L,0.51,0.15)); ap=approx(L,0.51)
    print('L=',L,' exact(up,down)=',ex,' approx=',ap,' rel.err',[abs(a-b)/b for a,b in zip(ex,ap)])
# 測定値から2通りの解釈
for (bu,bd) in [(80,320),(50,290)]:
    for kt,D in [((bu+bd)/2,(bd-bu)/2),((bd-bu)/2,(bu+bd)/2)]:
        print((bu,bd),' L=',kt/kap*V/2,' u=',D*V/(2*fc))
print('consistency: (1.70-1.445)/0.5 =',(1.70-1.445)/0.5)

# 登録した答えとの照合（ドップラーの公式を使わず、音が出た時刻と届いた時刻を追って位相の差から求める）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.signal import hilbert
_V,_u,_f,_L,_t,_s=sp.symbols('V u f L t s',positive=True)
_tr=sp.solve(_L-_u*_s-_V*(_t-_s),_s)[0]                      # 時刻0に L にいる反射板で反射した時刻（O に戻る時刻が t）
_te=sp.simplify(2*_tr-_t)                                    # スピーカーを出た時刻（行きと帰りは同じ道のり）
_rate=sp.simplify(sp.diff(_te,_t))                           # 1秒に届く波の数÷1秒に出た波の数
def _b(sg,L_,u_,V_,fc_,k_,h=1e-4):                           # 上昇 sg=+1、下降 −1。時刻0に送信音が fc を通る。直接音と反射音の位相の差が変わる速さ
    ph=lambda t:fc_*t+sg*k_*t*t/2                            # 送信音の位相÷2π
    te=lambda t:2*(t-(L_-u_*t)/(V_-u_))-t                    # 反射時刻 t−(L−ut)/(V−u)
    d=lambda t:ph(t)-ph(te(t))
    return abs(d(h)-d(-h))/(2*h)
assert abs(float(_te.subs({_V:3.1,_u:.4,_L:1.7,_t:2.3}))-(2*(2.3-(1.7-.4*2.3)/2.7)-2.3))<1e-12
_tex=[]
for V_,fc_,k_,L_,u_ in [(340.,4.1e4,1.9e4,2.3,.23),(331.,3.7e4,2.3e4,.31,.37)]:    # 1組目は距離の項、2組目はドップラーの項が大きい
    _tex+=[('1 b+',_b(1,L_,0,V_,fc_,k_),2*k_*L_/V_,1e-6),('1 b-',_b(-1,L_,0,V_,fc_,k_),2*k_*L_/V_,1e-6),
           ('3 b+',_b(1,L_,u_,V_,fc_,k_),abs(2*k_*L_/V_-2*u_*fc_/V_),5e-3),('3 b-',_b(-1,L_,u_,V_,fc_,k_),2*k_*L_/V_+2*u_*fc_/V_,5e-3)]
    assert _b(1,L_,-u_,V_,fc_,k_)>_b(-1,L_,-u_,V_,fc_,k_)    # 遠ざかるときは b+ の方が大きい
assert _tex[0][2]>2*.23*4.1e4/340 and _tex[4][2]<2*.37*3.7e4/331
# 静止した反射板：2つの音の和をつくり、包絡線の谷を数える（1秒間、30〜50 kHz の上昇）
_n=np.arange(400000)/4e5; _ph=lambda t:2*np.pi*(3e4*t+1e4*t*t)
_env=abs(hilbert(np.sin(_ph(_n))+np.sin(_ph(_n-2*1.70/340))))[4000:-4000]; _lo=_env<1
_cnt=np.sum(_lo[1:]&~_lo[:-1])/.98; assert abs(_cnt-2*2e4*1.70/340)<3
# (4) 近似しない式で (L,u) を総当たり。u<0 は遠ざかる向き
_LL,_UU=np.meshgrid(np.linspace(.01,5,1000),np.linspace(-2,2,1601))
_r1=np.maximum(abs(_b(1,_LL,_UU,340.,4e4,2e4)-80),abs(_b(-1,_LL,_UU,340.,4e4,2e4)-320))
_L2=_LL-_UU*.50; _r2=np.maximum(abs(_b(1,_L2,_UU,340.,4e4,2e4)-50),abs(_b(-1,_L2,_UU,340.,4e4,2e4)-290))
_one=_r1<2; _two=_one&(_r2<2)&(_L2>0)
assert (_UU[_one]>0).all() and set(np.round(_LL[_one],1))=={1.0,1.7}      # 1回の測定では近づく向きの2つの解だけが残る
assert _two.any() and np.ptp(_LL[_two])<.05 and np.ptp(_UU[_two])<.02     # 2回目を使うと1つに決まる
from scipy.optimize import fsolve
_sol=lambda g:fsolve(lambda z:[_b(1,*z,340.,4e4,2e4)-80,_b(-1,*z,340.,4e4,2e4)-320],g,xtol=1e-9)
_A,_B=_sol([1.6,.5]),_sol([1.0,.9]); _r=lambda x:float(f'{x:.1e}')
_tex+=[('4 残る解 L',_r(_B[0]),1.0,1e-9),('4 残る解 u',_r(_B[1]),.85,1e-9)]
for _m,_c,_a,_e in _tex: assert abs(_c-_a)<=_e*abs(_a),(_m,_c,_a)          # 名前、計算、答え、ずれの範囲
check(__file__,[('2','振動数',_f*_rate),('2','1次までの近似式',_f*(1+_u*sp.diff(_rate,_u).subs(_u,0))),('4','距離',_r(_A[0])),('4','速さ',_r(_A[1]))],
      vals=[{_V:340.,_u:21.7,_f:613.},{_V:3.1,_u:.47,_f:1.9}])
print('丸める前',_A,_B,'うなりの数',_cnt,'記述の式',len(_tex),'個と一致')
