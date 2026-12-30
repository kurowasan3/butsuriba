# K20213-1 verification: gravity-induced phase in neutron interferometer with lambda/2 contamination
import sympy as sp, numpy as np
from scipy.optimize import minimize_scalar
m,g,h,l,s,lam,al,v0=sp.symbols('m g h ell s lambda_0 alpha v_0',positive=True)
# exact wavelength on DC side
v1=sp.sqrt(v0**2-2*g*s*sp.sin(al)); lam1=h/(m*v1)
dphi_exact=2*sp.pi*l*(1/lam - 1/lam1)   # path ABC: AB at lam0, path ADC: DC at lam1 (AD,BC identical)
dphi_exact=dphi_exact.subs(v0,h/(m*lam))
ser=sp.series(dphi_exact.subs(g,sp.Symbol('eps')*g),sp.Symbol('eps'),0,2).removeO().subs(sp.Symbol('eps'),1)
print('first order dphi =',sp.simplify(ser))

# ---- new (4): general contamination fraction w ----
ph,w=sp.symbols('phi w',positive=True)
Iw=(1-w)*(1+sp.cos(ph))+w*(1+sp.cos(ph/2))
dI=sp.diff(Iw,ph)
fac=-sp.sin(ph/2)*(2*(1-w)*sp.cos(ph/2)+w/2)
print('dI/dphi - factored form =',sp.simplify(sp.expand_trig(dI-fac)))
cst=-w/(4*(1-w))
Imin=sp.simplify((2*(1-w)*sp.Symbol('c')**2+w*sp.Symbol('c')+w).subs(sp.Symbol('c'),cst))
print('I at min =',sp.simplify(Imin),'  ratio formula check:',sp.simplify(Imin/2-(w-w**2/(8*(1-w)))/2))
print('w=1/2 ratio:',sp.nsimplify(Imin.subs(w,sp.Rational(1,2))/2),'  boundary |c|=1 at w=',sp.solve(sp.Eq(w/(4*(1-w)),1),w))
for wv in [0.05,0.3,0.5,0.75,0.85]:
    ps=np.linspace(1e-6,2*np.pi,400001); Iv=(1-wv)*(1+np.cos(ps))+wv*(1+np.cos(ps/2))
    dd=np.diff(Iv); k=np.argmax(dd>0) if (dd>0).any() else len(ps)-1
    pred=2*np.arccos(-wv/(4*(1-wv))) if wv<0.8 else 2*np.pi
    print(' w=%.2f first min phi num %.5f pred %.5f ratio num %.5f   lambda\'/lambda0 = %.4f'%(wv,ps[k],pred,Iv[k]/2,np.pi/pred))

# 登録した答えとの照合（エネルギー保存と、経路に沿った 2π/λ の積分から計算し直す）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.integrate import quad
from scipy.optimize import brentq
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_V,_e,_D,_f1,_D2=sp.symbols('V epsilon Delta phi_1 D2',positive=True)
_v1=sp.solve(m*_V**2/2+m*g*s*sp.sin(al)-m*v0**2/2,_V)[0]               # DC の高さは s sinα
_r=sp.series((v0/_v1).subs(g,_e*g),_e,0,2).removeO().subs(_e,1)         # λ1/λ0=v0/v1 の1次まで
_dph=sp.series((2*sp.pi*l*m*(v0-_v1)/h).subs(g,_e*g),_e,0,2).removeO().subs(_e,1).subs(v0,h/(m*lam))   # AB と DC の位相の差
# 全経路の位相を数値積分（m=h=1、v0=1、平行四辺形の傾き 70°）：AD と BC は等しく、差は1次の式に近づく
def _path(G,a,v=1.,L=300.,S=40.):
    k=lambda y: 2*np.pi*np.sqrt(v*v-2*G*y*np.sin(a)); u=S/np.sin(np.radians(70))   # y は Σ 内で AB からの距離
    side=quad(lambda t:k(t*np.sin(np.radians(70))),0,u)[0]
    return (k(0)*L+side)-(side+k(S)*L), 2*np.pi*G*L*S/v*np.sin(a)
for _G in (1e-5,1e-6): _x,_y=_path(_G,.7); assert 0<_x/_y-1<_G*40            # ずれは gs/v0² の程度
_half=_path(1e-8,.7,v=2.)[0]/_path(1e-8,.7)[0]; assert _ok(_half,.5,1e-6); _half=round(_half,5)   # 波長 λ0/2（速さ2倍）の位相差の割合（gs/v0² の誤差を落とす）
assert [k for k in range(1,9) if _ok(k*.5,1)]==[2]                             # 2d sinθ=λ0 で λ0/2 が満たす次数は 2 だけ
# (4) 計数を走査して初めての極小を探す（答えの式は使わない）
_I=lambda p,W:(1-W)*(1+np.cos(p))+W*(1+np.cos(_half*p))
_dI=lambda p,W:-(1-W)*np.sin(p)-W*_half*np.sin(_half*p)
def _first(W):
    P=np.linspace(1e-4,4*np.pi-1e-4,20001); k=np.argmax(_dI(P,W)>0); return brentq(_dI,P[k-1],P[k],args=(W,),xtol=1e-13)
check(__file__, [('1','v_1',_v1),('1','λ_1',lam*_r),('2','Δφ_1',_dph),('3','Δφ_2',_half*_D*_f1),
    ('4','(i) cos(φ*/2)',lambda q:np.cos(_first(q[w])/2)),('4','(i) 計数の比',lambda q:_I(_first(q[w]),q[w])/_I(0,q[w]))],
  vals=[{m:1.3,g:.37,h:.83,l:2.9,'l':2.9,s:.61,lam:.47,al:.71,v0:2.3,_D:.7,_f1:1.9,w:.37},{m:.7,g:.52,h:1.9,l:1.7,'l':1.7,s:.43,lam:1.21,al:1.23,v0:3.1,_D:1.3,_f1:.6,w:.71}])
_lo,_hi=.5,.95                                                          # 初めての極小が 2π より前にある w の上限を二分法で
for _ in range(30): _c=(_lo+_hi)/2; _lo,_hi=(_c,_hi) if _first(_c)<2*np.pi-1e-4 else (_lo,_c)
_tex=[('4 w の境',_lo,4/5,1e-6),('4 w=1/2 の比',_I(_first(.5),.5)/2,7/32,1e-9),('4 w≧4/5 の極小',_first(.9),2*np.pi,1e-6)]
_K=.83                                                                   # Δφ1=K λ0 sinα とおき、極小の α から π=K λ' sinα で λ' を出す
for _W in (.2,.5,.77):
    _sa=_first(_W)/(_K*1.7); _tex.append((f'4 λ\'/λ0 w={_W}',np.pi/(_K*_sa)/1.7,np.pi/(2*np.arccos(-_W/(4*(1-_W)))),1e-6))
    assert _first(_W)>np.pi and np.pi/(_K*_sa)<1.7                       # φ*>π、λ'<λ0
assert _ok(_first(1e-7),np.pi,1e-6)                                      # w→0 で φ*→π
for _m,_c,_a,_t in _tex: assert _ok(_c,_a,_t),_m
print('PHY-PHO-011：記述の式',len(_tex),'個と一致')
