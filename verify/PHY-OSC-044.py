import sympy as sp, numpy as np
a,h,g,w,f,r,r0,z0=sp.symbols('a h g omega f r r0 z0',positive=True)
k=w**2/(2*g)
# regime 1: center above bottom: z=z0+k r^2
V1=sp.integrate(2*sp.pi*r*(z0+k*r**2),(r,0,a))
z0s=sp.solve(sp.Eq(V1,sp.pi*a**2*f*h),z0)[0]
W1=sp.solve(sp.Eq(z0s+k*a**2,h),w)
print('regime1 Omega',W1,' center height at Omega',sp.simplify(z0s.subs(w,W1[0])))
# regime 2: dry spot radius r0: z=k(r^2-r0^2)
V2=sp.integrate(2*sp.pi*r*k*(r**2-r0**2),(r,r0,a))
sol=sp.solve([sp.Eq(V2,sp.pi*a**2*f*h),sp.Eq(k*(a**2-r0**2),h)],[w,r0],dict=True)
print('regime2',sol)
# numeric brute: for f=1/4 and f=2/3, find max omega with volume conserved
def rim(om,fv,av=1,hv=1,gv=9.8):
    kk=om**2/(2*gv)
    # try regime1
    z0v=fv*hv-kk*av**2/2
    if z0v>=0: return z0v+kk*av**2
    # regime2: solve pi*kk*(a^2-r0^2)^2/2 = pi a^2 f h
    X=np.sqrt(2*av**2*fv*hv/kk)  # a^2-r0^2
    return kk*X
from scipy.optimize import brentq
for fv in [0.25,0.4,0.5,2/3]:
    Om=brentq(lambda o:rim(o,fv)-1,1e-3,100)
    pred= 2*np.sqrt(9.8*(1-fv)) if fv>=0.5 else np.sqrt(9.8/fv)
    print(fv,Om,pred)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
# (2) の式も同じ値の組で比べる（f≧1/2 のときは下の数値計算で確かめる）
_vals=[{a:.31,h:.52,g:9.8,w:4.3,f:.23,r:.17}, {a:.87,h:1.6,g:9.8,w:2.9,f:.41,r:.52}]
_sl=sp.symbols('_sl'); _slope=sp.solve(sp.Eq(w**2*r-g*_sl,0),_sl)[0]     # 液面の接線 (1,傾き) と見かけの重力 (ω^2 r,-g) が垂直
_w1=sp.solve(sp.Eq(z0s,0),w)[0]                              # 中心の液面が底に達する
check(__file__, [('1','Δz/Δr',_slope), ('2','Ω',W1[0]), ('3','ω_1',_w1), ('4','Ω',sol[0][w]), ('4','r_0',sol[0][r0])], vals=_vals)
assert sp.simplify(sp.integrate(_slope,r)-k*r**2)==0         # 液面は z0+ω^2 r^2/(2g)
_n=lambda ex,fv: float(ex.subs({a:1,h:1,g:9.8,f:fv}))
for fv in [.25,.4,.5,.62,2/3]:                               # 体積一定で縁の高さが h になる角速度
    Om=brentq(lambda o:rim(o,fv)-1,1e-3,100); assert abs(Om/_n(W1[0] if fv>=.5 else sol[0][w],fv)-1)<1e-9, fv
    assert (_n(_w1,fv)<Om) == (fv<.5) or fv==.5, fv          # f<1/2 のときだけ，あふれる前に底が露出する
    if fv<.5: assert abs(1-2*fv-_n(sol[0][r0],fv)**2)<1e-9 and abs(Om**2/19.6*(1-_n(sol[0][r0],fv)**2)-1)<1e-9
