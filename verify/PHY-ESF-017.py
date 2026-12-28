# Q113-1: charged conducting spherical shell cut by a plane: force on cap, lift-off condition
import numpy as np, sympy as sp
th,h,R,Q,e0,sm,g=sp.symbols('theta h R Q epsilon0 sigma_m g',real=True,positive=True)
sig=Q/(4*sp.pi*R**2); p=sig**2/(2*e0)
th0=sp.acos(h/R)
Fz=sp.integrate(p*sp.cos(th)*2*sp.pi*R**2*sp.sin(th),(th,0,th0))
print('Fz',sp.factor(sp.simplify(Fz)),' vs p*pi(R^2-h^2):',sp.simplify(Fz-p*sp.pi*(R**2-h**2)))
mcap=sm*2*sp.pi*R*(R-h)
Q2=sp.solve(sp.Eq(Fz,mcap*g),Q)[0]**2; print('Q^2 threshold',sp.factor(sp.simplify(Q2)))
# limit h->R: local condition sigma^2/(2e0)=sigma_m g
print('limit check', sp.simplify((Q2/(16*sp.pi**2*R**4)/(2*e0)).subs(h,R)))
# Monte Carlo direct Coulomb force between cap (z>h) and rest, R=1, Q=1, k=1
rng=np.random.default_rng(2)
hv=0.3; N=40000
def pts(n):
    v=rng.normal(size=(n,3)); return v/np.linalg.norm(v,axis=1)[:,None]
ests=[]
for rep in range(30):
    P=pts(N); cap=P[P[:,2]>hv]; rest=P[P[:,2]<=hv]
    q=1.0/N
    # sample subsets to limit cost
    A=cap[:3000]; B=rest[:3000]
    wA=len(cap)/len(A); wB=len(rest)/len(B)
    d=A[:,None,:]-B[None,:,:]; r=np.linalg.norm(d,axis=2)
    ests.append((q*q*wA*wB*d[:,:,2]/r**3).sum())
print('MC Fz',np.mean(ests),'+-',np.std(ests)/np.sqrt(30))
# theory with k=1/(4 pi e0)=1 -> e0=1/(4pi)
print('theory',float(Fz.subs({Q:1,R:1,h:hv,e0:1/(4*np.pi)})))
# numbers: R=0.20 m, sigma_m=0.050 kg/m^2, hemisphere h=0
vals={R:0.20,sm:0.050,g:9.8,e0:8.85e-12,h:0}
print('Q hemisphere [C]',float(sp.sqrt(Q2.subs(vals))))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.integrate import quad
from scipy.optimize import brentq
def _F(s,Qv=None,hv=None):              # 面電荷の圧力を使わず，平面 z=h（球の外側）を通るマクスウェルの応力から求めたキャップの力（上向き正）。球内の電場は 0
    Rv,ev=s[R],s[e0]; hv=s[h] if hv is None else hv; c=(s[Q] if Qv is None else Qv)/(4*np.pi*ev)
    f=lambda u:ev/2*c*c*((u-hv*hv)-hv*hv)/u**3*np.pi            # u=r^2，Ez=c h/r^3，Eρ=c ρ/r^3，2πρdρ=π du
    return quad(lambda w:f(Rv*Rv/w)*Rv*Rv/w**2,0,1,epsabs=0,epsrel=1e-7)[0]
def _W(s,hv=None):                      # 重さ：球帯を細かく足す
    hv=s[h] if hv is None else hv; return s[sm]*s[g]*quad(lambda t:2*np.pi*s[R]**2*np.sin(t),0,np.arccos(hv/s[R]),epsrel=1e-11)[0]
def _Qm(s,hv=None):
    q0=brentq(lambda y:np.log(_F(s,np.exp(y),hv)/_W(s,hv)),-60,30,xtol=1e-13); return np.exp(q0)
_vals=[{Q:1.7,R:.83,h:.31,e0:.46,sm:1.2,g:9.8},{Q:2.9,R:1.6,h:-.72,e0:1.3,sm:.37,g:3.4}]
_num0={R:.20,sm:.050,g:9.8,e0:8.85e-12,h:0.}; _Q0=_Qm(_num0); print('Q_min(h=0) =',_Q0)
check(__file__, [('2','F',_F), ('4','h=0のときのQ_min',float(f'{_Q0:.1e}'))], vals=_vals)       # 有効数字2桁に丸めて比べる
assert all(_F(s)>0 for s in _vals)                                   # 上向き
assert abs(np.mean(ests)-float(Fz.subs({Q:1,R:1,h:hv,e0:1/(4*np.pi)})))<4*np.std(ests)/30**.5   # 電荷どうしのクーロン力の和
_tex=[('3 Qmin',_Qm,lambda s:8*np.pi*s[R]**2*(s[e0]*s[sm]*s[g]*s[R]/(s[R]+s[h]))**.5),           # 記述欄の式（名前、計算、答え）
      ('4 h→R',lambda s:(_Qm(s,s[R]*(1-1e-7))/(4*np.pi*s[R]**2))**2/(2*s[e0]),lambda s:s[sm]*s[g])]
for _n,_c,_f in _tex:
    for _s in _vals: assert abs(_c(_s)/_f(_s)-1)<1e-6, _n
for _s in _vals:
    _q=[_Qm(_s,x*_s[R]) for x in np.linspace(-.98,.98,41)]; assert all(np.diff(_q)<0)              # h が大きいほど Q_min は小さい
    assert _F(_s,1.001*_Qm(_s))>_W(_s)>_F(_s,.999*_Qm(_s))                                       # 不等号の向き
    assert abs(_Qm(_s)/_Qm(_s,_s[R]*(1-1e-7))-(2*_s[R]/(_s[R]+_s[h]))**.5)<1e-6                  # 解説の √(2R/(R+h)) 倍
assert 8.5e4<_Q0/(4*np.pi*8.85e-12*.20)<9.5e4                         # 解説の電位 約9×10^4 V
