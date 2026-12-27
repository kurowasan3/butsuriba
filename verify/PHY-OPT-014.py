# P49-1: two incoherent source slits (separation s) -> double slit (d) -> screen; exact geometry numeric
import numpy as np, sympy as sp
lam,L,R=600e-9,2.0,1.0
def I_single(ys,d,x,extra1=0.0):
    # ys: source y; slits at +-d/2; path via S1 + extra1 (glass in front of S1)
    p1=np.hypot(L,ys-d/2)+np.hypot(R,x-d/2)+extra1
    p2=np.hypot(L,ys+d/2)+np.hypot(R,x+d/2)
    return np.abs(np.exp(2j*np.pi*p1/lam)+np.exp(2j*np.pi*p2/lam))**2
def vis(I): return (I.max()-I.min())/(I.max()+I.min())
s=1.0e-3
x=np.linspace(-5e-3,5e-3,20001)
# (1) single source at +s/2: zeroth-order fringe near x=-sR/(2L)
d=0.3e-3
I=I_single(s/2,d,x); xs=x[np.abs(x)<1e-3]; Is=I[np.abs(x)<1e-3]
print('zeroth fringe near', xs[np.argmax(Is)], 'expected', -s*R/(2*L), 'fringe spacing', lam*R/d)
# (2)(3) visibility vs d for two sources
ds=np.linspace(0.05e-3,1.5e-3,300)
V=[vis(I_single(s/2,dd,x)+I_single(-s/2,dd,x)) for dd in ds]
i0=np.argmax(np.array(V)<0.02); print('first vanish d ~',ds[i0],'expected',lam*L/(2*s))
print('vis at d=lam L/s', vis(I_single(s/2,lam*L/s,x)+I_single(-s/2,lam*L/s,x)))
# inverse with d1=0.60mm
print('s from d1=0.6mm:', lam*L/(2*0.60e-3))
# (4) glass plate in front of S1: extra path (n-1)t
dd=0.3e-3; ex=(1.5-1)*2e-6
Ia=I_single(s/2,dd,x)+I_single(-s/2,dd,x); Ib=I_single(s/2,dd,x,ex)+I_single(-s/2,dd,x,ex)
print('vis without/with plate at S1', vis(Ia), vis(Ib))
k=np.argmax(Ia*(np.abs(x)<lam*R/dd/2)); k2=np.argmax(Ib*(np.abs(x-ex*R/dd)<lam*R/dd/2))
print('shift of central max', x[k2]-x[k], 'expected +(n-1)tR/d =', ex*R/dd)
# plate in front of source A1: adds same phase to both paths -> identical pattern (trivially), check
# (5) continuous source width w
w=1.0e-3
def Icont(d):
    ys=np.linspace(-w/2,w/2,401); return sum(I_single(y,d,x) for y in ys)
Vc=[(dd,vis(Icont(dd))) for dd in np.linspace(0.6e-3,1.6e-3,21)]
print('continuous vis min at', min(Vc,key=lambda t:t[1]), 'expected d=lam L/w', lam*L/w)
# symbolic: path difference
y,ds_,Ls,x_,Rs=sp.symbols('y d L x R',positive=True)
diff=sp.series(sp.sqrt(Ls**2+(y+ds_/2)**2)-sp.sqrt(Ls**2+(y-ds_/2)**2),Ls,sp.oo,2).removeO()
print('A->S2 minus A->S1 ~',sp.simplify(diff))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_s,_d,_x,_L,_R,_l,_n,_t,_w,_y=sp.symbols('s d x L R lambda n t w y',positive=True); _m=sp.symbols('m')
_lin=lambda a_,D_: sp.simplify(sp.limit(D_*(sp.sqrt(D_**2+(a_+_d/2)**2)-sp.sqrt(D_**2+(a_-_d/2)**2)),D_,sp.oo)/D_)      # S2 経由−S1 経由（遠方の1次）
_X=sp.symbols('X',real=True)
_pd=lambda y_,ex_=0: _lin(y_,_L)+_lin(_X,_R)-ex_               # 光源の位置 y_、S1 側の余分な光路 ex_
_xb=lambda y_,ex_=0: sp.solve(sp.Eq(_pd(y_,ex_),_m*_l),_X)[0]
_x1=_xb(_s/2)
_dph=2*sp.pi/_l*(_pd(_s/2)-_pd(-_s/2))                         # A1 の縞と A2 の縞の位相のずれ
_d1=sp.solve(sp.Eq(_dph,sp.pi),_d)[0]                          # はじめて消える d
_s3=sp.solve(sp.Eq(_d1.subs({_l:6e-7,_L:2.0}),0.60e-3),_s)[0]
_sh=sp.simplify(_xb(_s/2,(_n-1)*_t)-_x1); assert sp.simplify(_xb(-_s/2,(_n-1)*_t)-_xb(-_s/2)-_sh)==0        # A1、A2 の縞が同じだけ動く
_K=2*sp.pi*sp.diff(_pd(_y),_y)/_l; _u=sp.symbols('u',positive=True)
_co=sp.integrate(sp.cos(_u*_y),(_y,-_w/2,_w/2)); _u0=min(sp.solve(_co.subs(_w,1),_u),key=float)/_w           # 幅 w にわたる和が 0 になる最小の u
_d5=sp.solve(sp.Eq(_K,_u0),_d)[0]
_vals=[{_m:3,_l:6.1e-7,_R:1.3,_d:.41e-3,_s:.83e-3,_L:1.9,_n:1.52,_t:3.7e-6,_w:.77e-3},{_m:-2,_l:4.7e-7,_R:.86,_d:.29e-3,_s:1.21e-3,_L:2.6,_n:1.38,_t:5.3e-6,_w:1.31e-3}]
check(__file__, [('1','x',_x1), ('3','s',float(f'{float(_s3):.1e}')), ('4','(a) の移動距離',_sh), ('5','d',_d5)], vals=_vals)
# (1) 厳密な経路：片方の光源だけの明線の位置
_xx=np.linspace(-6e-3,6e-3,60001); _I=I_single(.5e-3,.3e-3,_xx); _pk=_xx[1:-1][(_I[1:-1]>_I[:-2])&(_I[1:-1]>=_I[2:])]
_ex=np.array([float(_x1.subs({_m:i,_l:lam,_R:R,_d:.3e-3,_s:1e-3,_L:L})) for i in range(-2,4)])
assert len(_pk)==len(_ex) and np.allclose(_pk,_ex,atol=2e-6)
# (2) 厳密な経路で d を走査し、鮮明さの 0 と極大をすべて拾う（s=1.0 mm、λL/s=1.2 mm）
_xc=np.linspace(-3e-3,3e-3,6001)
_ds=np.arange(.2e-3,4.0e-3,.01e-3); _V=np.array([vis(I_single(.5e-3,q,_xc)+I_single(-.5e-3,q,_xc)) for q in _ds])
_lo=_ds[1:-1][(_V[1:-1]<_V[:-2])&(_V[1:-1]<=_V[2:])]; _hi=_ds[1:-1][(_V[1:-1]>_V[:-2])&(_V[1:-1]>=_V[2:])]
_u1=lam*L/1e-3; print('消える d',_lo,' 鮮明な d',_hi)
_wl=[float(sp.solve(sp.Eq(_dph,(2*k_+1)*sp.pi),_d)[0].subs({_l:lam,_L:L,_s:1e-3})) for k_ in range(3)]
_wh=[float(sp.solve(sp.Eq(_dph,2*k_*sp.pi),_d)[0].subs({_l:lam,_L:L,_s:1e-3})) for k_ in (1,2,3)]
assert len(_lo)==3 and np.allclose(_lo,_wl,atol=1.1e-5) and np.allclose(_wl,[(2*k_+1)*_u1/2 for k_ in range(3)])
assert len(_hi)==3 and np.allclose(_hi,_wh,atol=1.1e-5) and np.allclose(_wh,[k_*_u1 for k_ in (1,2,3)])
assert all(vis(I_single(.5e-3,q,_xc)+I_single(-.5e-3,q,_xc))<.01 for q in _wl) and all(vis(I_single(.5e-3,q,_xc)+I_single(-.5e-3,q,_xc))>.99 for q in _wh)
# (4) (a) 鮮明さは同じで +x へ、(b) A1 の光の両方の経路に同じ光路が加わる：強さは変わらない
assert abs(vis(Ia)-vis(Ib))<1e-3 and abs((x[k2]-x[k])/(ex*R/dd)-1)<2e-3 and x[k2]>x[k]
_ph=np.exp(2j*np.pi*ex/lam); _p=[np.hypot(L,s/2-g_*dd/2)+np.hypot(R,x-g_*dd/2) for g_ in (1,-1)]
_Ic=np.abs(_ph*np.exp(2j*np.pi*_p[0]/lam)+_ph*np.exp(2j*np.pi*_p[1]/lam))**2+I_single(-s/2,dd,x); assert np.allclose(_Ic,Ia,atol=1e-9)
# (5) 厳密な経路：0.6〜1.6 mm の走査で最も鮮明さが小さい d。鮮明さは積分の式（最初の 0 が _u0）とも合う
_mn=min(Vc,key=lambda q:q[1]); assert abs(_mn[0]-float(_d5.subs({_l:lam,_L:L,_w:w})))<1e-6 and _mn[1]<.02
assert all(abs(q[1]-abs(float((_co/_w).subs({_u:(_K.subs({_d:q[0],_l:lam,_L:L})),_w:w}))))<.01 for q in Vc)
