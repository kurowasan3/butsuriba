# J079-1: partial reflection standing wave of sound pressure; recover r, delta, absorption; velocity sensor
import numpy as np, sympy as sp
A=1.0; f=500.0; V=340.0; lam=V/f; k=2*np.pi/lam; r=0.5; delta=np.pi/2
w=2*np.pi*f; ls=np.linspace(0,0.6,60001); ts=np.linspace(0,1/f,400,endpoint=False)
# incident p_i(x,t)=A sin(wt-kx); reflected at x=0 lagging delta: r A sin(wt+kx-delta); point at x=-l
P=np.array([np.max(np.abs(A*np.sin(w*ts+k*l)+r*A*np.sin(w*ts-k*l-delta))) for l in ls[::50]])
lsub=ls[::50]
print('pmax/pmin',P.max()/P.min(),' expected s=',(1+r)/(1-r))
# minima positions
from scipy.signal import argrelmin
idx=argrelmin(P)[0]; print('pressure minima l:',lsub[idx], ' spacing',np.diff(lsub[idx]),' lam/2=',lam/2)
# formula: delta = pi(1-2 l0/D) mod 2pi
D=lam/2; l0=lsub[idx][0]; print('l0=',l0,' delta from formula',np.pi*(1-2*l0/D),' true',delta)
# given data s=3, D=0.34, l0=0.085, f=500
s=3; print('V=',2*0.34*500,' r=',(s-1)/(s+1),' absorbed',4*s/(s+1)**2,' delta/pi',(1-2*0.085/0.34))
# velocity: u ∝ p_i - p_r
U=np.array([np.max(np.abs(A*np.sin(w*ts+k*l)-r*A*np.sin(w*ts-k*l-delta))) for l in lsub])
iu=argrelmin(U)[0]; print('velocity minima',lsub[iu],' ratio',U.max()/U.min())
# symbolic amplitude
l,kk,rr,dd=sp.symbols('l k r delta',real=True)
z=sp.exp(sp.I*kk*l)+rr*sp.exp(sp.I*(-kk*l-dd))
print(sp.simplify(sp.expand(z*sp.conjugate(z)).rewrite(sp.cos)))

# 登録した答えとの照合（(1) の遅れだけから音圧を作り、極小・極大を走査で「測って」、もとの V、r、δ に戻るかを見る）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
def _p2(x,t,q): return q['r']*q['A']*np.sin(2*np.pi*q['f']*(t+x/(q['f']*q['λ']))-q['δ'])       # 表面の振動が |x|/V=−x/V だけ遅れて届く
def _p(x,t,q): return q['A']*np.sin(2*np.pi*(q['f']*t-x/q['λ']))+_p2(x,t,q)
_amp=lambda F,l,q: np.hypot(F(-l,0,q),F(-l,.25/q['f'],q))                                      # 単振動の振幅（1/4 周期ずらした2つの値から）
def _v(x,t,q): h=1e-4*q['λ']; return (_p(x+h,t,q)-_p(x-h,t,q))/(2*h)*q['λ']                     # 運動方程式より、空気の加速度は −∂p/∂x に比例
def _ext(F,q,sg):                                                                              # l≧0 の極小（sg=1）・極大（−1）の位置を全部
    h=1e-3*q['λ']; g=lambda l:sg*(_amp(F,l+h,q)**2-_amp(F,l-h,q)**2); s_=np.linspace(-.013,1.61,400)*q['λ']; y=g(s_)
    r_=[brentq(g,s_[i],s_[i+1],xtol=1e-15) for i in range(399) if y[i]<0<=y[i+1]]; return [z for z in r_ if z>-1e-9*q['λ']]
def _meas(F,q):                                                                                # 極小の間隔、最初の極小、最大、最小
    a_=_ext(F,q,1); b_=_ext(F,q,-1); return a_[1]-a_[0],a_[0],_amp(F,b_[0],q),_amp(F,a_[0],q)
_dl=lambda l_,D_: np.pi-2*np.pi*l_/D_ if l_<=D_/2 else 3*np.pi-2*np.pi*l_/D_                      # 答え (3) の δ の式（下の表で比べる）
_sets=[]; _tex=[]
for q in [dict(A=1.3,r=.37,λ=.83,δ=1.13,f=2.1,l=.29,x=-.47,t=.31),dict(A=.71,r=.62,λ=1.9,δ=4.57,f=.83,l=.77,x=-1.21,t=1.7)]:
    D_,l_,M_,m_=_meas(_p,q); q.update({'D':D_,'l_0':l_,'s':M_/m_}); _sets.append(q)
    _ts=np.linspace(0,1/q['f'],20001); assert abs(abs(_p(-q['l'],_ts,q)).max()-_amp(_p,q['l'],q))<1e-6    # 時間で走査した最大値とも一致
    _tex.append((f'3 δ={q["δ"]}',q['δ'],_dl(l_,D_),1e-6))
assert _sets[0]['l_0']<_sets[0]['D']/2<_sets[1]['l_0']                                           # 場合分けの両方を使った
for d_ in np.linspace(.01,2*np.pi-.01,60):                                                      # δ の全範囲で場合分けが成り立ち、抜けが無い
    q=dict(_sets[0],δ=d_); D_,l_,*_=_meas(_p,q); assert -1e-9<=l_<D_ and abs(_dl(l_,D_)-d_)<1e-6
# (4) 測定値に合う V、r、δ を探す（δ は 0〜2π を走査して全部）
_q=lambda V_,r_,d_:dict(A=1.,r=r_,λ=V_/500,δ=d_,f=500.)
_V=brentq(lambda z:_meas(_p,_q(z,.4,1.))[0]-.340,200,600); _r=brentq(lambda z:np.divide(*_meas(_p,_q(_V,z,1.))[2:])-3.0,.05,.95)
_g=lambda z:_meas(_p,_q(_V,_r,z))[1]-.085; _ds=np.linspace(0,2*np.pi-1e-6,90); _y=[_g(z) for z in _ds]
_d=[brentq(_g,_ds[i],_ds[i+1]) for i in range(89) if _y[i]*_y[i+1]<0 and abs(_y[i]-_y[i+1])<.1]; assert len(_d)==1    # 差 .1 以上は l_0 が D から 0 へ飛ぶ所
_o=_q(_V,_r,_d[0]); _D5,_l5,_M5,_m5=_meas(_v,_o)                                                 # (5) 速度の振幅
assert abs(_l5-_ext(_p,_o,-1)[0])<1e-6                                                          # 音圧の極大の位置と同じ
_tex.append(('5 距離',_l5,.255,1e-5))
for _m,_c,_a,_e in _tex: assert abs(_c-_a)<=_e*abs(_a),(_m,_c,_a)                                # 名前、計算、答え、ずれの範囲
_2=lambda z:float(f'{z:.1e}')
check(__file__,[('1','p_2',lambda s_:_p2(s_['x'],s_['t'],s_)),('2','P(l)',lambda s_:_amp(_p,s_['l'],s_)),('2','最大値',lambda s_:_meas(_p,s_)[2]),('2','最小値',lambda s_:_meas(_p,s_)[3]),
  ('3','V',lambda s_:s_['f']*s_['λ']),('3','r',lambda s_:s_['r']),('3','η',lambda s_:1-s_['r']**2),
  ('4','V',_2(_V)),('4','r',_2(_r)),('4','η',_2(1-_r**2)),('4','δ',_d[0]),('5','最大値と最小値の比（最大値÷最小値）',_2(_M5/_m5))],vals=_sets)
print('丸める前',_V,_r,1-_r**2,_d[0]/np.pi,'π',_l5,_M5/_m5,'記述の式',len(_tex),'個と一致')
