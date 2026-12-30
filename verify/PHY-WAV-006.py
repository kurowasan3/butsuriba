# N01-1: mirror-image source near a wall
import sympy as sp, numpy as np
lam=1.0
# conditions: back half-line path diff = 2a must be half-integer; parallel half-line nodes count = 3
sols=[]
for twoa2 in np.arange(0.5,20,0.5):   # 2a in units of lam/2 grid -> check half-integers only
    twoa=twoa2
    if abs((twoa-0.5)%1)>1e-9: continue
    # nodes on parallel line x>0: Delta(x)=sqrt(4a^2+x^2)-x in (0,2a) strictly, decreasing
    cnt=sum(1 for m in range(100) if 0<(m+0.5)<twoa-1e-12)
    if cnt==3: sols.append(twoa/2)
print("a =",sols)
a=sp.Rational(7,4); x=sp.symbols('x',positive=True)
for D in [sp.Rational(5,2),sp.Rational(3,2),sp.Rational(1,2)]:
    s=sp.solve(sp.sqrt(4*a**2+x**2)-x-D,x); print("Delta",D,"x=",s)
# segment OA nodes: s from wall, diff 2s, 0<s<a
print("OA nodes", [sp.Rational(2*m+1,4) for m in range(10) if 0<sp.Rational(2*m+1,4)<a])
# move source by delta: 2(a+delta)=4 -> delta
print("delta", sp.Rational(4,2)-a)
print("nodes on parallel line when 2a=4:", sum(1 for m in range(100) if 0<m+0.5<4))
# numerical brute force: amplitude along parallel line
xs=np.linspace(1e-4,200,2000001); ph=2*np.pi*(np.sqrt(4*1.75**2+xs**2)-xs)
amp=np.abs(2*np.cos(ph/2)); 
idx=np.where((amp[1:-1]<amp[:-2])&(amp[1:-1]<amp[2:])&(amp[1:-1]<1e-2))[0]+1
print("numeric node x:", xs[idx])

# 登録した答えとの照合（採点欄が無いので表で比べる。反射波の道のりは、壁で折れる道のうち最短のものを数値で探し、鏡像は使わない）
from scipy.optimize import brentq
def _refl(a_,d_,h_):                           # O（壁から a_）→壁→点（壁から d_、O から壁に平行に h_）の最短の道のり
    s_=brentq(lambda s:s/np.hypot(a_,s)-(h_-s)/np.hypot(d_,h_-s),-1e-9-h_*1e-9,h_+1e-9,xtol=1e-15,rtol=1e-14); return np.hypot(a_,s_)+np.hypot(d_,h_-s_)
_d1=lambda a_,s_:_refl(a_,a_+s_,0.)-s_          # ℓ1 上、O から s_ の点の経路差
_d2=lambda a_,x_:_refl(a_,a_,x_)-x_            # ℓ2 上、O から x_ の点の経路差
def _roots(f,xs):
    y_=[f(x_) for x_ in xs]; return [brentq(f,p,q,xtol=1e-14,rtol=1e-13) for p,q,c,d in zip(xs,xs[1:],y_,y_[1:]) if c*d<0]
def _still(a_,w_): return _roots(lambda x_:np.cos(np.pi*_d2(a_,x_)/w_),w_*np.geomspace(1e-5,1e4,700))       # 合成振幅 2|cos(πΔ/λ)| が 0 の点を全部
_tex=[]                                        # 名前、計算、答え
for _w in (.83,2.7):                           # 波長
    _tex+=[('1 経路差',_d1(a_,s_),2*a_) for a_ in (.6,1.9) for s_ in (.01,.7,40.)]
    _as=_roots(lambda a_:np.cos(np.pi*_d1(a_,.37)/_w),_w*np.linspace(.013,3.1,200)); assert len(_as)==6        # ℓ1 が静かになる a を全部
    _tex+=[(f'1 条件 2a (k={k_})',2*a_,(k_+1/2)*_w) for k_,a_ in enumerate(_as)]
    _cnt=[len(_still(a_,_w)) for a_ in _as]; assert _cnt==list(range(6)),_cnt                                     # 3個になる a は1つだけ
    _a0=_as[_cnt.index(3)]; _x=_still(_a0,_w)
    _tex+=[('2 a',_a0,7/4*_w),('3 最も近い点',_x[0],6/5*_w),('3 最も遠い点',_x[-1],12*_w),('3 中間の点',_x[1],10/3*_w)]
    _a1=_roots(lambda a_:np.sin(np.pi*_d1(a_,.37)/_w),np.linspace(_a0,_a0+1.3*_w,60))[0]                           # 初めて振幅が2倍になる
    _tex+=[('4 動かす距離',_a1-_a0,1/4*_w),('4 振動しない点の数',len(_still(_a1,_w)),4)]
for _n,_p,_a in _tex: assert abs(_p-_a)<=1e-6*abs(_a),(_n,_p,_a)
assert len(idx)==3 and np.allclose(xs[idx],[6/5,10/3,12],atol=2e-4)                                              # 上の振幅の走査とも一致
print('PHY-WAV-006：答えの式・数値',len(_tex),'個と一致')
