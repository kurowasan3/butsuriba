# S0409-1 complementary gratings (Babinet): numerical sum over many point sources
import numpy as np, sympy as sp
d=1.0; N=40; M=400
def amp(wf,s,start=0.0):
    """amplitude in direction with sin(theta)/lambda = s; open part [start, start+wf*d] in each period"""
    tot=0
    for k in range(N):
        x=k*d+start+(np.arange(M)+0.5)/M*wf*d
        tot+=np.sum(np.exp(2j*np.pi*s*x))*(wf*d/M)
    return tot
w=1/3
G=np.array([amp(w,m) for m in range(5)]); Gc=np.array([amp(1-w,m,start=w) for m in range(5)])
print('G : I_m/I_0',np.round(abs(G)**2/abs(G[0])**2,5))
print('G\': I_m/I_0',np.round(abs(Gc)**2/abs(Gc[0])**2,5))
print('|G_m|,|G\'_m|,|G_m+G\'_m| :',[(round(abs(a),4),round(abs(b),4),round(abs(a+b),8)) for a,b in zip(G,Gc)])
for s in [0.37,1.21]:
    print('generic s=',s,' |G|=',abs(amp(w,s)),' |G\'|=',abs(amp(1-w,s,start=w)),' open plate=',abs(amp(1.0,s)))
x=sp.symbols('x')
print('I1/I0 w=d/3:',sp.simplify((sp.sin(sp.pi/3)/(sp.pi/3))**2),'  w=2d/3:',sp.simplify((sp.sin(2*sp.pi/3)/(2*sp.pi/3))**2))
print('I2/I1 :',sp.simplify((sp.sin(2*x)/(2*x))**2/(sp.sin(x)/x)**2))
print('cos^2 x = 1/4 :',sp.solve(sp.Eq(sp.cos(x)**2,sp.Rational(1,4)),x))
print('numeric 27/(4pi^2)=',27/(4*np.pi**2),' 27/(16pi^2)=',27/(16*np.pi**2))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq, minimize_scalar
_gx,_gw=np.polynomial.legendre.leggauss(60)
def _am(x0,x1,s_):                                        # すき間 x0〜x1（周期 1）の細い光源の和。s=d sinθ/λ
    return sum(_gw*np.exp(2j*np.pi*s_*((x0+x1)/2+(x1-x0)/2*_gx)))*(x1-x0)/2
def _peak(s_):                                            # 間隔 d の光源 12 個の和が鋭く強め合う m 番目の方向 sinθ
    F_=lambda q_: -abs(np.exp(2j*np.pi*np.arange(12)*s_['d']*q_/s_['lam']).sum())
    q=np.linspace(0,1,4001); v_=np.array([-F_(t_) for t_ in q]); i_=[k_ for k_ in range(1,4000) if v_[k_]>=v_[k_-1] and v_[k_]>v_[k_+1] and v_[k_]>10]
    k_=i_[int(s_['m'])-1]; return minimize_scalar(F_,bounds=(q[k_-1],q[k_+1]),method='bounded',options=dict(xatol=1e-12)).x
def _I(s_,comp=False,zero=False):                         # G（comp なら G'）の m 次（zero なら 0 次）の強さ
    f_=s_['w']/s_['d']; o_=0 if zero else s_['d']*_peak(s_)/s_['lam']; return abs(_am(f_,1,o_) if comp else _am(0,f_,o_))**2
_rt=lambda f_: abs(_am(0,f_,2))**2/abs(_am(0,f_,1))**2-.25      # I2/I1-1/4
_fs=np.linspace(.0013,.9987,1500); _rs=[_rt(f_) for f_ in _fs]
_roots=[brentq(_rt,p_,q_) for p_,q_,u_,v_ in zip(_fs,_fs[1:],_rs,_rs[1:]) if u_*v_<0]; assert len(_roots)==2      # 0<w/d<1 のすべての解
_P=lambda f_: sum(abs(_am(0,f_,k_))**2 for k_ in range(-25,26))      # 次数の強さの和（格子が無いとき 1。残りの高い次数は 0.005 以下）
_dec=[f_ for f_ in _roots if abs(_P(f_)-2/3)<.01]; assert len(_dec)==1; _dec=_dec[0]
_v40=[{'d':1.73,'w':.61,'lam':.42,'m':2},{'d':2.9,'w':1.87,'lam':.53,'m':3}]
check(__file__, [('1','sin(θ_m)',_peak), ('1','I_m/I_0',lambda s_:_I(s_)/_I(s_,zero=True)), ('2',"I'_0/I_0",lambda s_:_I(s_,True,True)/_I(s_,zero=True)),
      ('3','w/d としてありうる値',_roots), ('3','決定した w/d',_dec), ('3','I_1/I_0',abs(_am(0,_dec,1))**2/abs(_am(0,_dec,0))**2)], vals=_v40)
for _s in _v40:
    _f=_s['w']/_s['d']
    assert abs(2*np.pi*_s['w']*_peak(_s)/_s['lam']/(2*np.pi*_s['m']*_s['w']/_s['d'])-1)<1e-6      # すき間の両端の位相差 Φ_m
    for _k in range(1,8): assert abs(_am(0,_f,_k)+_am(_f,1,_k))<1e-12                         # 同じ振幅・逆位相、I'_m=I_m
assert [k_ for k_ in range(1,16) if abs(_am(0,_dec,k_))<1e-9]==[3,6,9,12,15]                  # 現れない次数
assert np.all(abs(G+Gc)[1:]<1e-4*abs(G[0]))               # 上の直接の和でも逆位相（400 分割の誤差 (πmw/dM)^2/6≦7e-5 の範囲）
