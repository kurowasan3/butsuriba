# Q172-1 thick solenoid winding: heat independent of wire size; two-layer optimum; continuous limit
import sympy as sp
a,b,c,d,d1,d2,l,rho,mu,B,I=sp.symbols('a b c d d1 d2 ell rho mu0 B I',positive=True)
# single wire, square cross-section d x d
N=(b-a)*l/d**2; Lw=N*sp.pi*(a+b); Rw=rho*Lw/d**2
Ireq=B*l/(mu*N); P=sp.simplify(Ireq**2*Rw); V=sp.simplify(Ireq*Rw)
print('P=',sp.factor(P),' V=',sp.factor(V),' I=',sp.factor(Ireq))
# two layers series, same I
N1=(c-a)*l/d1**2; N2=(b-c)*l/d2**2
R1=rho*N1*sp.pi*(a+c)/d1**2; R2=rho*N2*sp.pi*(c+b)/d2**2
Ib=B*l/(mu*(N1+N2)); P2=sp.simplify(Ib**2*(R1+R2))
x=sp.symbols('x',positive=True)  # x = d1^2/d2^2
P2x=sp.simplify(P2.subs(d1,sp.sqrt(x)*d2))
xs=sp.solve(sp.diff(P2x,x),x); print('x opt=',[sp.simplify(s) for s in xs])
Pmin=sp.simplify(P2x.subs(x,xs[0])); print('Pmin=',sp.factor(Pmin))
K=sp.pi*rho*l*(B/mu)**2
w1=(c+a)/(c-a); w2=(b+c)/(b-c)
print('check formula', sp.simplify(Pmin-K/(1/w1+1/w2)))
sub={c:2*a,b:3*a}
print('uniform/K',sp.simplify((P/K).subs(sub)),' opt/K',sp.simplify((Pmin/K).subs(sub)),' ratio',sp.simplify((Pmin/P).subs(sub)), ' d1/d2=',sp.sqrt(sp.simplify(xs[0].subs(sub))))
# continuous limit: J(r)=A/r ; B/mu=int J dr ; P/(rho l)= int J^2 2 pi r dr
r,A=sp.symbols('r A',positive=True)
Aval=sp.solve(sp.Eq(sp.integrate(A/r,(r,a,b)),B/mu),A)[0]
Pc=sp.simplify(rho*l*sp.integrate((Aval/r)**2*2*sp.pi*r,(r,a,b)))
print('Pcont/K=',sp.simplify(Pc/K), float((Pc/K).subs(b,3*a)))
# check with N-layer discrete optimum (generic) numerically approaches
import numpy as np
for n in [2,10,1000]:
    edges=np.linspace(1,3,n+1); w=(edges[1:]+edges[:-1])/(edges[1:]-edges[:-1]); print(n,1/np.sum(1/w))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_l=sp.symbols('l',positive=True); _e=lambda f: sp.sympify(f).subs(l,_l)
_vals=[{a:.7,b:2.3,c:1.2,d:.013,_l:41.,rho:1.7,mu:.6,B:1.9}, {a:1.4,b:1.9,c:1.75,d:.004,_l:23.,rho:.45,mu:2.2,B:.8}]
_r12=sp.sqrt(xs[0]); assert len(xs)==1
_rt=(Pmin/P).subs(sub); _ri=(Pc/P).subs(b,3*a)
check(__file__, [('1','P_1',_e(P)), ('2','d_1/d_2',_r12), ('2','P_2の最小値',_e(Pmin)), ('2','P_2/P_1の最小値',_rt), ('3','P_∞',_e(Pc)), ('3','b=3aのときのP_∞/P_1',round(float(_ri.subs(a,1)),2))], vals=_vals)
_tex=[('1 I',Ireq,B*d**2/(mu*(b-a))), ('1 V',V,sp.pi*rho*l*B*(a+b)/(mu*d**2)), ('2 d1/d2',_r12.subs(sub),sp.sqrt(sp.Rational(3,5))), ('3 比',_ri,1/sp.log(3))]
for _n,_c,_f in _tex:                     # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(_e(_f).subs(_s),_e(_c).subs(_s)), _n
assert round(float(_r12.subs(sub).subs(a,1)),2)==.77
for _s in _vals:                          # d によらない・最小であることを数値で
    _pn=sp.lambdify((d1,d2),P2.subs(l,_l).subs(_s)); _g=np.linspace(.05,3,5901)*.01; _y=_pn(_g,.01)
    assert abs(_g[_y.argmin()]/.01-float(_r12.subs(_s)))<6e-4 and _ok(_y.min(),_e(Pmin).subs(_s)) and _ok(_pn(.013,.013),_e(P).subs(_s))
    assert sp.diff(sp.simplify(P),d)==0
    # 1巻きずつ足した抵抗（r の中央値×2π×ρ/d²）と電流から P_1
    _nl=400; _dd=(_s[b]-_s[a])/_nl; _rr=_s[a]+_dd*(np.arange(_nl)+.5); _nt=_s[_l]/_dd; _Iq=_s[B]*_s[_l]/(_s[mu]*_nl*_nt)
    assert _ok(_Iq**2*_s[rho]*2*np.pi*_rr.sum()*_nt/_dd**2,_e(P).subs(_s))
# (3) n 層に分けて各層の電流密度を最適化すると、j は 1/r に近づき、消費電力は P_∞ に近づく（どの層分けでも P_∞ より小さくならない）
for _nl,_tl in ((2,.04),(20,1e-3),(400,1e-5)):
    _ed=np.linspace(1,3,_nl+1); _dr=np.diff(_ed); _vol=np.pi*(_ed[1:]**2-_ed[:-1]**2)
    _M=np.block([[np.diag(2*_vol),-_dr[:,None]],[_dr[None,:],np.zeros((1,1))]]); _jj=np.linalg.solve(_M,np.r_[np.zeros(_nl),1.])[:-1]
    _p=(_vol*_jj**2).sum(); _pi=2*np.pi/np.log(3); assert _pi<_p<_pi*(1+_tl) and np.ptp(_jj*(_ed[1:]+_ed[:-1]))<1e-9
print('近似前の値 d1/d2',float(_r12.subs(sub).subs(a,1)),'P2/P1',float(_rt),'P∞/P1',float(_ri.subs(a,1)))
