# J143-1 検証: 光電管の電流-電圧特性の形（放出方向の分布と電極の形）
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
rng=np.random.default_rng(1)
Nmc=400000
# (a) 立体角一様: 1-cos(theta) が [0,1] 一様 -> cos = 1-u
ca=1-rng.random(Nmc)
# (b) Lambert: sin^2 が一様 -> cos = sqrt(1-u)
cb=np.sqrt(1-rng.random(Nmc))
for x in [0.0,0.1,0.25,0.5,0.81,1.0]:   # x = eV/K0
    fa=np.mean(ca**2>=x); fb=np.mean(cb**2>=x)
    print(f'x={x}: MC(a)={fa:.4f} theory={1-np.sqrt(x):.4f} | MC(b)={fb:.4f} theory={1-x:.4f}')
# half current voltages
print('half (a): x=',0.25,' (b):',0.5)
# (5) 同心球: k=a/b
def frac_sphere(x,k):
    s=(1-x)/k**2
    if s>=1: return 1.0
    return 1-np.sqrt(1-s)
k=0.5
sa=np.sqrt(1-ca**2)
for x in [0.5,0.75,0.8,0.9,0.99]:
    mc=np.mean(1-x-sa**2*k**2>=0)
    print(f'sphere k={k} x={x}: MC={mc:.4f} theory={frac_sphere(x,k):.4f}')
# 軌道の数値積分で到達判定を確認（m=1, K0=1, a=1, b=2, 電位は同心球）
def reaches(theta,x,a=1.0,b=2.0):
    K0=1.0; m=1.0; v0=np.sqrt(2*K0/m)
    # U(r) = x*K0*(1/a-1/r)/(1/a-1/b)  (電子の位置エネルギー)
    c=x*K0/(1/a-1/b)
    def f(t,y):
        r=np.hypot(y[0],y[1]); F=-c/r**2  # 外向き正: 電子は内向きに押し戻される
        return [y[2],y[3],F*y[0]/r/m,F*y[1]/r/m]
    y0=[a,0,v0*np.cos(theta),v0*np.sin(theta)]
    ev_out=lambda t,y: np.hypot(y[0],y[1])-b; ev_out.terminal=True; ev_out.direction=1
    ev_in=lambda t,y: np.hypot(y[0],y[1])-a*0.999; ev_in.terminal=True; ev_in.direction=-1
    s=solve_ivp(f,[0,100],y0,events=[ev_out,ev_in],rtol=1e-10,atol=1e-12)
    return len(s.t_events[0])>0
x=0.8
thc=np.arcsin(np.sqrt((1-x)/k**2))
for th in [thc-0.02,thc+0.02, 0.3, 1.2]:
    print('theta',round(th,3),'reach',reaches(th,x),'pred',th<=thc)
X=sp.symbols('x'); print('(a) dI/dV at x=0 ->', sp.limit(sp.diff(1-sp.sqrt(X),X),X,0,'+'))

# 登録した答えとの照合（板に垂直な等加速度運動と、中心力の軌道から、P に届く角の範囲を求め直す）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_e,_N,_V,_K0,_m,_L,_c=sp.symbols('e N V K_0 m L c',positive=True)       # c=cosθ、L は極板間隔
_reach=(sp.sqrt(2*_K0/_m)*_c)**2/(2*_e*_V/(_m*_L))                      # 減速度 eV/(mL) で進める距離
_cc=sp.solve(_reach-_L,_c)[0]; assert not _cc.has(_L) and not _cc.has(_m)  # ちょうど届く cosθ（間隔によらない）
_Ia,_Ib=_e*_N*(1-_cc),_e*_N*(1-_cc**2)                                  # 問題文の分布：1-cosθ、sin²θ
_x=sp.Symbol('x',positive=True); _fa,_fb=[sp.lambdify(_x,sp.simplify((q/(_e*_N)).subs(_V,_x*_K0/_e))) for q in (_Ia,_Ib)]
_ha,_hb=[brentq(lambda t:q(t)-.5,1e-9,1) for q in (_fa,_fb)]             # 電流が半分になる eV/K0
_fit=[q for q,t in ((_fa,_ha),(_fb,_hb)) if _ok(t,.30/1.20)]; assert _fit==[_fa]   # (3) は (a) だけが合う
_r3=_fit[0](.75/1.20); print('(3) 丸める前',_r3)
check(__file__, [('2','分布(a)の I',_Ia),('2','分布(b)の I',_Ib),('2','分布(a)の倍率',_ha),('2','分布(b)の倍率',_hb),('3','電流の倍率',float(f'{_r3:.1e}'))],
      vals=[{'e':1.3,_e:1.3,_N:2.7,_V:.41,_K0:.97},{'e':.6,_e:.6,_N:1.9,_V:1.13,_K0:1.7}])
# (4) 同心球（K0=m=a=1）。角運動量 √2 sinθ を保ち、途中のすべての r で動径方向の運動エネルギーが 0 以上なら届く
def _Er(r,th,X,b): return 1-X*(1-1/r)/(1-1/b)-(np.sqrt(2)*np.sin(th)/r)**2/2
def _go(th,X,b): return _Er(np.linspace(1,b,4001),th,X,b).min()>=-1e-12
def _thc(X,b):                                                          # 届く最大の θ（二分法）
    lo,hi=0,np.pi/2
    if _go(hi-1e-9,X,b): return hi
    for _ in range(45): q=(lo+hi)/2; lo,hi=(q,hi) if _go(q,X,b) else (lo,q)
    return lo
_n=0
for _b in (1.6,3.):
    _k=1/_b; _xb=1-_k**2                                                # 答え：電流が減り始める eV/K0
    assert _thc(_xb*(1-1e-6),_b)==np.pi/2 and _thc(_xb*(1+1e-5),_b)<np.pi/2-1e-4      # 境の前後
    assert not _go(.01,1.,_b) and not _go(0,1.0001,_b)                    # eV=K0 で 0
    for _X in (_xb+.2*_k**2,_xb+.7*_k**2):
        _t=_thc(_X,_b); _n+=2
        assert _ok(1-_k**2*np.sin(_t)**2,_X,1e-6), '4 条件'
        assert _ok(1-np.cos(_t),1-np.sqrt(1-_b**2*(1-_X)),1e-6), '4 電流'
        assert reaches(_t-.01,_X,b=_b) and not reaches(_t+.01,_X,b=_b)    # 軌道の数値積分とも一致
assert all(_thc(_X,200.)==np.pi/2 for _X in (.3,.9,.9999))                # a≪b では eV<K0 の間ずっと eN（階段状）
for _X in (.1,.5,.9): assert _ok(np.mean(ca**2>=_X),_fa(_X),.02) and _ok(np.mean(cb**2>=_X),_fb(_X),.02)   # 乱数の計算とも一致
print('PHY-PHO-012：記述の式',_n,'個と一致')
