# K20033-1 verification: photon scattered at 90 deg by particle (nonrelativistic recoil), then sticking & moving emitter
import sympy as sp
h,c,m,phi,nu,nup,u,w,T,r=sp.symbols('h c m phi nu nu_p u w T r',positive=True)
eqs=[sp.Eq(h*nu/c,m*u*sp.cos(phi)),sp.Eq(h*nup/c,m*u*sp.sin(phi)),sp.Eq(h*nu-h*nup,m*u**2/2)]
sol=sp.solve(eqs,[nu,nup,u],dict=True)
print(sol)
s=[x for x in sol if x[u]!=0][0]
print('u=',sp.simplify(s[u]),' nu=',sp.simplify(s[nu]),' nu\'=',sp.simplify(s[nup]))
dl=sp.simplify(c/s[nup]-c/s[nu]); print('lambda\'-lambda =',dl)
# merging with 2m
W=sp.simplify(m*u/(3*m)); dU=sp.simplify(m*u**2/2-3*m*W**2/2); print('w=',W,' dU=',dU)
# emission durations: source moves +x at w, emits from t=0 to T, observer ahead at distance L
L=sp.symbols('L',positive=True)
tA=(T+(L-w*T)/c)-(L/c); tB=(T+(L+w*T)/c)-(L/c)
print('tauA=',sp.simplify(tA),' tauB=',sp.simplify(tB))
tauA,tauB=sp.symbols('tau_A tau_B',positive=True)
print(sp.solve([sp.Eq(tauA,T*(1-w/c)),sp.Eq(tauB,T*(1+w/c))],[w,T],dict=True))
# nu in terms of w to leading order: u=3w, cos-sin = u/(2c)
e=sp.symbols('e',positive=True)
ph=sp.pi/4-sp.asin(e/sp.sqrt(2))  # cos(phi)-sin(phi)=sqrt2 sin(pi/4-phi)=e
print('check cos-sin:',sp.simplify(sp.cos(ph)-sp.sin(ph)))
nu_e=sp.simplify(s[nu].subs(phi,ph))
print('nu series in e:',sp.series(nu_e,e,0,2))
print('nu leading with e=3w/(2c):',sp.simplify(sp.series(nu_e,e,0,2).removeO().subs(e,3*w/(2*c))))
# numeric example
import math
mm=1.67e-27; cc=3e8; hh=6.63e-34; ww=3.0e4
print('example nu for proton, w=3e4:', 3*mm*cc*ww/(math.sqrt(2)*hh))
nu2=2*m*c**2*sp.cos(phi)*(sp.cos(phi)-sp.sin(phi))/h; nup2=2*m*c**2*sp.sin(phi)*(sp.cos(phi)-sp.sin(phi))/h
print('lambda shift = h/(mc sin2phi)? residual:',sp.simplify(c/nup2-c/nu2-h/(m*c*sp.sin(2*phi))))

# 登録した答えとの照合（保存則を成分で解き直す。近似の答えは相対論の式とも比べる）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
import numpy as np
from scipy.optimize import fsolve
_h,_c,_m,_ph,_u,_w,_T,_L,_rh,_tA,_tB=sp.symbols('h c m phi u w T L rho tau_A tau_B',positive=True); _a,_b=sp.symbols('a b')
_P=sp.solve([_a/_c-_m*_u*sp.cos(_ph), _b/_c-_m*_u*sp.sin(_ph)],[_a,_b])               # 光子のエネルギー a=hν、b=hν′（運動量の2成分）
_U=sp.solve(sp.expand((_P[_a]-_P[_b]-_m*_u**2/2)/_u),_u)[0]                            # エネルギー保存（u≠0）
_nu,_np=[_P[k].subs(_u,_U)/_h for k in (_a,_b)]
_W=sp.solve(_m*_u-(_m+2*_m)*_w,_w)[0]; _dU=_m*_u**2/2-3*_m*_W**2/2
_arr=lambda s:(_T+(_L-s*_w*_T)/_c)-_L/_c                                               # 最後の光と最初の光の届く時刻の差（s=+1 は前方）
_ab=sp.solve([_arr(1)-_tA,_arr(-1)-_tB],[_w,_T],dict=True)[0]
_wr=_ab[_w].subs(_tB,_rh*_tA)                                                          # τB/τA=ρ
_g=lambda s: _nu.subs(_ph,sp.pi/4-sp.asin(3*s/(2*sp.sqrt(2)*_c)))                       # u=3w と (1) から φ（cosφ−sinφ=√2 sin(π/4−φ)）
_n5=sp.diff(_g(_w),_w).subs(_w,0)*_wr; assert sp.simplify(_g(0))==0                     # w/c の1次
_sets=[{_h:1.3,_c:2.9,_m:.71,_ph:.763,_u:.37,_w:.41,_T:1.7,_tA:.93,_tB:1.21,_rh:1.013},{_h:.57,_c:1.6,_m:2.3,_ph:.69,_u:.83,_w:.19,_T:.61,_tA:2.1,_tB:2.9,_rh:1.21}]
check(__file__, [('1','u',_U),('2','ν',_nu),('2',"ν'",_np),('2',"λ'-λ",_c/_np-_c/_nu),('3','w',_W),('3','ΔU',_dU),('4','τ_A',_arr(1)),('4','τ_B',_arr(-1)),
                 ('4','w',_ab[_w]),('4','T',_ab[_T]),('5','ν',_n5)], vals=_sets)
_ex=np.linspace(.001,np.pi/2-.001,20001); _uu=sp.lambdify(_ph,_U/_c)(_ex); _ok=_ex[(_uu>1e-9)&(_uu<.01)]
assert _ok.max()<np.pi/4 and _ok.min()>np.pi/4-.005                                    # 0<u≪c になるのは π/4 の少し下だけ
_tex=[]
for _e in (.01,.003):                                                                  # 相対論（mc=1、光子の運動量 e）で解く
    _q,_px=fsolve(lambda z:[_e+1-z[0]-np.sqrt(1+z[1]**2+z[0]**2), z[1]-_e],[_e,_e],xtol=1e-14)   # 散乱光子の運動量、粒子の運動量の入射方向成分
    _pr=np.hypot(_px,_q); _be=_pr/np.sqrt(1+_pr**2); _f=np.arctan2(_q,_px); assert 0<np.pi/4-_f<_e
    _t=2*_e                                                                            # u/c の1次のずれまで許す
    _wn=_be/3; _rho=(1+_wn)/(1-_wn)
    _tex+=[('1 入射方向',_e,_be*np.cos(_f),_t),('1 散乱方向',_q,_be*np.sin(_f),_t),('1 エネルギー',_e-_q,_be**2/2,_t),('2 波長の変化÷(h/mc)',1/_q-1/_e,1.,1e-6),
           ('1 u/c',_be,2*(np.cos(_f)-np.sin(_f)),_t),('5 hν/mc²',_e,3/np.sqrt(2)*(_rho-1)/(_rho+1),_t)]
for _k,_p,_v,_t in _tex: assert abs(_p-_v)<=_t*abs(_v), (_k,_p,_v)
print('PHY-PHO-010：記述の式',len(_tex),'個と一致')
