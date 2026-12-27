# N44-1: inverse problem: coil with internal resistance; pickup coil isolates inductive emf
import numpy as np, sympy as sp
from scipy.integrate import quad
I0=2.0; Vflat=0.60; VQ=0.020; N1=2000; N2=80; l=0.50; mu0=4e-7*np.pi
k_up=I0/0.40; k_dn=-I0/0.10
r=Vflat/I0; M=VQ/k_up; L=M*N1/N2; S=L*l/(mu0*N1**2)
print('r=',r,' M=',M,' L=',L,' S=',S)
I=lambda t: k_up*t if t<0.4 else (I0 if t<0.8 else (I0+k_dn*(t-0.8) if t<0.9 else 0))
dI=lambda t: k_up if t<0.4 else (0 if t<0.8 else (k_dn if t<0.9 else 0))
V=lambda t: L*dI(t)+r*I(t)
for tt in [1e-9,0.4-1e-9,0.6,0.8+1e-9,0.9-1e-9]: print('V(%.3f)=%.4f'%(tt,V(tt)))
print('VQ during ramp-down magnitude',abs(M*k_dn))
Wdn=quad(lambda t:V(t)*I(t),0.8,0.9,points=[0.8,0.9])[0]
Wtot=sum(quad(lambda t:V(t)*I(t),a_,b_)[0] for a_,b_ in [(0,0.4),(0.4,0.8),(0.8,0.9)])
print('W(0.8-0.9)=',Wdn,'  W total=',Wtot,' Joule total=',sum(quad(lambda t:r*I(t)**2,a_,b_)[0] for a_,b_ in [(0,0.4),(0.4,0.8),(0.8,0.9)]))
# symbolic L/M=N1/N2 from solenoid formulas
mu,n1,n2,SS,ll=sp.symbols('mu0 N1 N2 S l',positive=True)
print('L/M =',sp.simplify((mu*n1**2*SS/ll)/(mu*n1*n2*SS/ll)))

# 登録した答えとの照合（記述だけの問題なので、答えの文中の式・数値と assert で比べる）
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*(abs(float(b)) or 1)
assert _ok(r,.30) and _ok(M,4.0e-3) and _ok(L,.10) and _ok(S,9.9e-3,.01)          # S だけ有効数字2桁に丸めてある
for _t in (.05,.23,.39): assert _ok(V(_t),.50+1.5*_t) and _ok(V(_t),.50+.30*I(_t))
for _t in (.41,.6,.79): assert _ok(V(_t),.60)
for _t in (.81,.86,.89): assert _ok(V(_t),-2.0+.30*I(_t))
assert _ok(V(1e-9),.50) and _ok(V(.4-1e-9),1.1) and _ok(V(.8+1e-9),-1.4) and _ok(V(.9-1e-9),-2.0)
assert _ok(Wdn,-.16) and _ok(Wtot,.68)
