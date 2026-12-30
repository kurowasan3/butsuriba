# Q197-1 床の上ではねる中性子の量子化（2∫p dx = nh）
import sympy as sp
m,g,H,x,h,n=sp.symbols('m g H x h n',positive=True)
I=sp.integrate(m*sp.sqrt(2*g*(H-x)),(x,0,H)); print('∫p dx =',sp.simplify(I))
Hn=sp.solve(sp.Eq(2*I,n*h),H)[0]; print('H_n=',sp.simplify(Hn))
lam=h/(m*sp.sqrt(2*g*Hn)); print('lambda/H =',sp.simplify(lam/Hn))
vals={m:1.675e-27,g:9.80,h:6.63e-34}
for k in (1,2,3,4):
    print(k,'H=',sp.N(Hn.subs(vals).subs(n,k)*1e6,4),'um')
E1=(m*g*Hn).subs(vals).subs(n,1); print('E1 J',sp.N(E1,3),' eV',sp.N(E1/1.60e-19,3))
# 時間：1往復の時間 2 sqrt(2H/g)
print('T1 ms',sp.N((2*sp.sqrt(2*Hn/g)).subs(vals).subs(n,1)*1e3,3))

# ---- new (4): dE/dn = h/T (correspondence), dimensional analysis ----
nH=4*m*sp.sqrt(2*g)*H**sp.Rational(3,2)/(3*h)
print('n(H) consistent with H_n:',sp.simplify(nH.subs(H,Hn)-n))
T=2*sp.sqrt(2*H/g)
dEdn=sp.simplify((m*g)/sp.diff(nH,H)); print('dE/dn - h/T =',sp.simplify(dEdn-h/T))
# alternative: dJ/dE = T where J=2∫p dx as function of E (H=E/(m g))
E=sp.symbols('E',positive=True)
J=(2*I).subs(H,E/(m*g)); print('dJ/dE - T =',sp.simplify(sp.diff(J,E)-T.subs(H,E/(m*g))))
# large-n: (E_{n+1}-E_n) T_n / h -> 1
En=m*g*Hn
ratio=sp.simplify((En.subs(n,n+1)-En)*T.subs(H,Hn)/h)
print('large-n limit of (E_{n+1}-E_n)T_n/h =',sp.limit(ratio,n,sp.oo), '  n=1 value:',sp.N(ratio.subs(n,1),4))
a_,b_,c_=sp.symbols('a b c')
print('dimension exponents:',sp.solve([a_+b_, 2*a_+c_-1, -a_-2*c_],[a_,b_,c_]))
print('H1 ratio for g/8:',sp.simplify(Hn.subs(g,g/8)/Hn),'  E1 ratio:',sp.simplify((En.subs(g,g/8))/En))

# 登録した答えとの照合（エネルギー保存・運動方程式と量子化の条件から、数値で解き直す）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_p=lambda M,G,Hh,X: M*np.sqrt(2*max(G*Hh-G*X,0))                          # 運動エネルギー＝mg(H-x)
_J=lambda M,G,Hh: 2*Hh*quad(lambda t:2*t*_p(M,G,Hh,Hh*(1-t*t)),0,1)[0]   # 2∫p dx（x=H(1-t²) と置いて積分）
def _Hq(M,G,hh,N):                                                       # 2∫p dx=Nh となる H
    L0=(hh**2/M**2/G)**(1/3); return L0*brentq(lambda y:_J(M,G,y*L0)/hh-N,1e-6,1e4,xtol=1e-14,rtol=1e-13)
def _T(G,Hh):                                                            # 往復の時間：床から打ち上げ、床に戻るまで
    ev=lambda t,y:y[0]; ev.terminal=True; ev.direction=-1
    u=np.sqrt(2*G*Hh); s=solve_ivp(lambda t,y:[y[1],-G],[0,9*u/G],[1e-12*Hh,u],events=ev,rtol=1e-10,atol=1e-13); return s.t_events[0][0]
_M,_G,_hh=1.675e-27,9.80,6.63e-34
_H1=_Hq(_M,_G,_hh,1); _E1=_M*_G*_H1/1.60e-19; print('(2) 丸める前 H1',_H1*1e6,'μm  E1',_E1,'eV')
_r2=lambda v: float(f'{v:.1e}'); assert _r2(_M*_G*17e-6/1.60e-19)==_r2(_E1)   # 丸めた H1 を使っても E1 は同じ
_sets=[{m:1.3,g:2.7,h:.83,H:1.9,x:.71,n:3},{m:.6,g:1.4,h:1.7,H:2.3,x:1.57,n:2}]
_a=lambda q: (q[m],q[g],q[h],q[n])
check(__file__, [('1','p(x)',lambda q:_p(q[m],q[g],q[H],q[x])),('1','H_n',lambda q:_Hq(*_a(q))),('2','H_1',_r2(_H1*1e6)),('2','E_1',_r2(_E1)),
  ('3','λ_n/H_n',lambda q:q[h]/_p(q[m],q[g],_Hq(*_a(q)),0)/_Hq(*_a(q))),('4','(i) T',lambda q:_T(q[g],q[H])),
  ('4','(ii) H_1 の倍率',_Hq(1.3,2.7/8,.83,1)/_Hq(1.3,2.7,.83,1)),('4','(ii) E_1 の倍率',_Hq(1.3,2.7/8,.83,1)/8/_Hq(1.3,2.7,.83,1))],vals=_sets)
_k=0
for _s in _sets:
    _m1,_g1,_h1,_n1=_a(_s); _Hh=_s[H]; _En=lambda N:_m1*_g1*_Hq(_m1,_g1,_h1,N); _d=1e-4
    _nn=_J(_m1,_g1,_Hh)/_h1; _dn=(_J(_m1,_g1,_Hh+_d)-_J(_m1,_g1,_Hh-_d))/(2*_d*_h1); _dE=(_En(_nn+_d)-_En(_nn-_d))/(2*_d)
    _tex=[('1 E_n',_En(_n1),(9*_n1**2*_h1**2*_m1*_g1**2/32)**(1/3)),('4 n(H)',_nn,4*_m1*np.sqrt(2*_g1)/(3*_h1)*_Hh**1.5),
          ('4 dn/dH',_dn,2*_m1*np.sqrt(2*_g1*_Hh)/_h1),('4 dE/dn',_dE,_h1/2*np.sqrt(_g1/(2*_Hh)))]
    for _w,_c,_f in _tex: assert _ok(_c,_f),_w
    assert _ok(_dE,_h1/_T(_g1,_Hh)); _k+=len(_tex)                         # dE/dn=h/T
    _q=[(_En(N+1)-_En(N))*_T(_g1,_Hq(_m1,_g1,_h1,N))/_h1 for N in (1,10,100,1000)]
    assert _ok(_q[0],.88,.01) and _q==sorted(_q) and _ok(_q[-1],1,1e-3)    # n が大きいほど (E_{n+1}-E_n)T/h は 1 に近づく
_A=sp.Matrix([[1,1,0],[2,0,1],[-1,0,-2]])                                 # h, m, g の kg・m・s の指数。解は1通り
assert _A.det()!=0 and list(_A.solve(sp.Matrix([0,1,0])))==[sp.Rational(2,3),-sp.Rational(2,3),-sp.Rational(1,3)]
print('PHY-PHO-014：記述の式',_k,'個と一致')
