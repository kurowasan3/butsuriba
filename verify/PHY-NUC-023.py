# S0610-1 accretion vs fusion energy, species-dependent ejection
import sympy as sp
G,M,m,R,Q,x,N=sp.symbols('G M m R Q x N',positive=True)
K=G*M*m/R
eta=sp.simplify(N*K/(N/4*Q)); print("eta",eta)
# energy per atom after burning fraction x of N H-atoms
nH=N*(1-x); nHe=N*x/4; E=N*x/4*Q
e=sp.simplify(E/(nH+nHe)); print("e(x)",e)
k=sp.symbols('k',positive=True)
xH=sp.solve(sp.Eq(e,k),x); print("x for e=k:",xH)
print("de/dx",sp.simplify(sp.diff(e,x)))
num=dict(G=6.67e-11,m=1.67e-27,Q=4.28e-12)
def vals(Mv,Rv):
    Kv=num['G']*Mv*num['m']/Rv
    eta=4*Kv/num['Q']
    xH=4*Kv/(num['Q']+3*Kv); xHe=4*(4*Kv)/(num['Q']+3*4*Kv)
    return Kv,eta,xH,xHe
print("NS",vals(2.8e30,1.2e4))
print("WD",vals(1.2e30,7.0e6))
print("K in MeV NS", vals(2.8e30,1.2e4)[0]/1.602e-13)
# brute-force check: for WD, scan x, find minimal x where e>=K and e>=4K
import numpy as np
Kv=vals(1.2e30,7.0e6)[0]; xs=np.linspace(0,1,2000001); ev=xs*num['Q']/(4-3*xs)
print("scan xH",xs[np.argmax(ev>=Kv)],"xHe",xs[np.argmax(ev>=4*Kv)])
# check energy conservation of counting: total energy shared = per-atom e * atoms
Nv=1000.;xv=0.3
print(abs(xv*Nv/4*num['Q'] - (Nv*(1-xv)+Nv*xv/4)*xv*num['Q']/(4-3*xv))<1e-20)

# ---- new (5): equal-speed sharing -> x_* = 4K/Q = eta ; ordering x_H < x_* < x_He ----
u=sp.symbols('u',positive=True)
mass_total=sp.simplify(nH*m+nHe*4*m); print("total mass after burning:",mass_total)
half_mu2=sp.solve(sp.Eq(E,sp.Rational(1,2)*mass_total*u**2),u)[0]
ke_per_m=sp.simplify(sp.Rational(1,2)*m*half_mu2**2); print("1/2 m u^2 =",ke_per_m)
xstar=sp.solve(sp.Eq(ke_per_m,k),x)[0]; print("x_* =",xstar)
xH_=4*k/(Q+3*k); xHe_=16*k/(Q+12*k)
print("x_* - x_H =",sp.factor(sp.simplify(xstar-xH_)),"   x_He - x_* =",sp.factor(sp.simplify(xHe_-xstar)))
# numeric sanity (WD values) and brute-force: for equal speed, both species escape iff x >= x_*
Kv=vals(1.2e30,7.0e6)[0]
print("WD x_H, x_*, x_He:",4*Kv/(num['Q']+3*Kv),4*Kv/num['Q'],16*Kv/(num['Q']+12*Kv))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_sig=lambda q,d: float(f'{float(q):.{d-1}e}')                # 有効数字 d 桁に丸める
_r,_K=sp.symbols('r K',positive=True)
_Kg=sp.integrate(G*M*m/_r**2,(_r,R,sp.oo))                   # 万有引力がする仕事＝得る運動エネルギー
_eta=(N*_K)/(N/4*Q)                                          # N 個の落下と、N/4 回の核融合
_eps=(N*x/4*Q)/(N*(1-x)+N*x/4)
_xm=lambda need: sp.solve(sp.Eq(_eps,need),x)[0]             # 脱出に必要なエネルギー（深さ）は質量に比例：H は K、He は 4K
_xH,_xHe=_xm(_K),_xm(4*_K)
_v2=sp.solve(sp.Eq(N*x/4*Q,(N*(1-x)*m+N*x/4*4*m)*u**2/2),u)[0]                         # 同じ速さ u
_xs=[sp.solve(sp.Eq(mu*_v2**2/2,mu/m*_K),x)[0] for mu in (m,4*m)]; assert sp.simplify(_xs[0]-_xs[1])==0      # H と He で共通
_need=sp.simplify(N*(1-x)*_K+N*x/4*4*_K)                     # 全原子の脱出に必要なエネルギーの和
_c={G:6.67e-11,m:1.67e-27,Q:4.28e-12}; _WD={**_c,M:1.2e30,R:7.0e6}; _NS={**_c,M:2.8e30,R:1.2e4}
_at=lambda f,s: float(f.subs(_K,_Kg).subs(s))
check(__file__, [('1','K',_Kg), ('1','η',_eta), ('2','ε',_eps), ('3','x_H',_xH), ('3','x_He',_xHe),
                 ('4','(a) η',_sig(_at(_eta,_WD),2)), ('4','(a) x_H',_sig(_at(_xH,_WD),2)), ('4','(a) x_He',_sig(_at(_xHe,_WD),2)), ('4','(b) η',_sig(_at(_eta,_NS),2)),
                 ('5','(i) x の最小値',_xs[0]), ('5','(ii) エネルギーの最小値',_need)],
      vals=[{G:1.3,M:2.7,m:.6,R:1.9,_K:.23,Q:1.7,x:.41,N:5.3}, {G:.7,M:5.1,m:1.4,R:.8,_K:.11,Q:.9,x:.87,N:2.9}])
_tex=[('5(i) x_*=η',_xs[0],4*_K/Q), ('5(ii) x_*-x_H',_xs[0]-_xH,12*_K**2/(Q*(Q+3*_K))), ('5(ii) x_He-x_*',_xHe-_xs[0],12*_K*(Q-4*_K)/(Q*(Q+12*_K))), ('5(ii) 最小のエネルギーに対応する x',sp.solve(sp.Eq(N*x/4*Q,_need),x)[0],4*_K/Q)]
for _n,_a,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in ({_K:.23,Q:1.7},{_K:.11,Q:.9}):
        _p,_q=float(_a.subs(_s)),float(_f.subs(_s)); assert abs(_p-_q)<=1e-9*abs(_q), (_n,_p,_q)
for _q in np.linspace(.001,.249,60):     # 4K<Q なら x_H<x_*<x_He≦1
    _s={_K:float(_q),Q:1.0}; assert 0<float(_xH.subs(_s))<float(_xs[0].subs(_s))<float(_xHe.subs(_s))<1
_g=np.linspace(0,1,2001); _e=_g*_c[Q]/(4-3*_g)               # (4)(b) どの x でも ε は K に届かない
assert _at(_K,_NS)>_c[Q] and _e.max()<_at(_K,_NS) and _e.max()<=_c[Q]*(1+1e-12)
assert abs(xs[np.argmax(ev>=Kv)]-_at(_xH,_WD))<1e-6 and abs(xs[np.argmax(ev>=4*Kv)]-_at(_xHe,_WD))<1e-6
