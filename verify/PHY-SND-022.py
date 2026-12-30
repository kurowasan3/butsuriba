# S0310-1: balloon drifting with wind; ground observer. Ground-frame brute force.
import numpy as np, sympy as sp
from scipy.optimize import brentq
V=340.0; w=20.0; D=500.0; f0=500.0
O=np.array([0.0,D])
def arrival(te):
    P=np.array([w*te,0.0])          # balloon position at emission (passes H=(0,0) at t=0)
    # in ground frame the wavefront circle centre drifts with wind: centre P+w*tau, radius V*tau
    g=lambda tau: np.linalg.norm(O-P-np.array([w*tau,0]))-V*tau
    tau=brentq(g,1e-9,1e4)
    return te+tau
def freq(te,h=1e-4):
    return f0*2*h/(arrival(te+h)-arrival(te-h))
# (1) far upwind / far downwind
print('(1) far approach', freq(-2e3), ' theory', f0*(V+w)/V)
print('    far recede ', freq(2e3), ' theory', f0*(V-w)/V)
# (2) emitted at H
print('(2) at H', freq(0.0), ' theory', f0*(1-w**2/V**2))
# (3) when heard frequency equals f0
te0=brentq(lambda te: freq(te)-f0,-200,0)
print('(3) emission x =',w*te0,' theory', -D*w/V, ' balloon position at hearing =', w*arrival(te0),' (0 expected)')
# general rule: f = f0(1 + w.n/V), n from balloon's position at reception to O
for te in [-30,-5,3,17]:
    ta=arrival(te); B=np.array([w*ta,0]); n=(O-B)/np.linalg.norm(O-B)
    print('    rule check te=%g: %.6f vs %.6f'%(te,freq(te),f0*(1+w*n[0]/V)))
# (4) harmonic mean
fp=f0*(V+w)/V; fm=f0*(V-w)/V
print('(4)', 2*fp*fm/(fp+fm), f0*(1-w**2/V**2))
a,b=sp.symbols('f_p f_m',positive=True)
F0=(a+b)/2; r=(a-b)/(a+b)
print('    symbolic', sp.simplify(F0*(1-r**2) - 2*a*b/(a+b)))

# 登録した答えとの照合（風に運ばれる円形の波面を1つずつ追い、出た時刻と届く時刻から振動数を出す。公式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def _hear(te,q):                                # B が x=w te（H が原点、右が風下）で出した波面が O=(0,D) に届く時刻
    V,w,D=q['V'],q['w'],q['D']; g=lambda s: np.hypot(w*te+w*s,D)-V*s      # 波面の中心は風で w s だけ流れ、半径は V s
    return te+brentq(g,0,1.01*np.hypot(w*te,D)/(V-w),xtol=1e-15,rtol=1e-15)
def _fr(te,q):                                  # 前後の短い時間に出た波の数 ÷ 届くのにかかった時間
    h=1e-4*max(q['D']/q['V'],abs(te)); return q['f_0']*2*h/(_hear(te+h,q)-_hear(te-h,q))
_far=lambda s: lambda q: _fr(s*3e4*q['D']/q['w'],q)                       # s=−1 はるか風上、+1 はるか風下
def _same(q):                                   # (3) 聞こえる振動数が f0 になる位置を、進路全体の走査ですべて探す
    ts=np.sinh(np.linspace(-9,9,1201))*q['D']/q['w']; y=[_fr(k,q)-q['f_0'] for k in ts]
    r=[brentq(lambda k:_fr(k,q)-q['f_0'],ts[i],ts[i+1],xtol=1e-13) for i in range(1200) if y[i]*y[i+1]<0]
    assert len(r)==1 and r[0]<0                 # 1か所だけで、H の風上側
    return r[0]
_sets=[dict(V=2.9,w=.83,D=1.7,f_0=1.31),dict(V=1.3,w=.91,D=.67,f_0=2.3)]
check(__file__, [('1','f_+',_far(-1)),('1','f_-',_far(1)),('2','f_H',lambda q:_fr(0.,q)),('3','H からの距離',lambda q:-q['w']*_same(q))], vals=_sets, tol=1e-6)
_tab=[]
for _q in _sets:
    _p,_m,_h=_far(-1)(_q),_far(1)(_q),_fr(0.,_q); _tab+=[('4 f_H',_h,2*_p*_m/(_p+_m),1e-6)]
    assert abs(_q['w']*_hear(_same(_q),_q))<1e-6*_q['D']                  # (3) 聞く瞬間に B は H にいる
    assert _m<_h<_q['f_0']<_p                   # H で出た音は f0 より低い
for _k,_c,_a,_t in _tab: assert abs(_c-_a)<=_t*abs(_a), (_k,_c,_a)
print('PHY-SND-022：記述の式',len(_tab),'個と一致')
