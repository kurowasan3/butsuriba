# K20133-1 verification
import sympy as sp
p,p1,V1=sp.symbols('p p1 V1',positive=True)
a=sp.Rational(5,3); b=sp.Rational(7,5)
VA=V1*(p1/p)**(1/a); VB=V1*(p1/p)**(1/b)
print('(1) VA=',VA,' VB=',VB, ' VB/VA=',sp.simplify(VB/VA))
ps=sp.solve(sp.Eq(VB,2*V1),p)[0]; print('(2) ps=',ps,float(ps/p1),' VA(ps)=',sp.simplify(VA.subs(p,ps)),float(VA.subs(p,ps)/V1))
pf=p1/32
VAf=sp.simplify(VA.subs(p,pf)); print('(3) VAf=',VAf)
dUA=sp.Rational(3,2)*(pf*VAf-p1*V1); dUB=sp.Rational(5,2)*(ps*2*V1-p1*V1)
Wtot=sp.simplify(-(dUA+dUB)); print('    W on piston =',Wtot, float(Wtot/(p1*V1)))
# independent check: integrate p dV_total numerically with stopper
import numpy as np
from scipy.integrate import quad
p1n=1.0;V1n=1.0
psn=float(ps.subs(p1,1))
# work = ∫ p dV_total ; parametrize by p. phase1: dVtot = dVA+dVB; phase2: only VA
dVA=lambda pp: -(3/5)*V1n*p1n**(3/5)*pp**(-8/5)
dVB=lambda pp: -(5/7)*V1n*p1n**(5/7)*pp**(-12/7)
w1=quad(lambda pp: -pp*(dVA(pp)+dVB(pp)), psn, 1)[0]
w2=quad(lambda pp: -pp*dVA(pp), 1/32, psn)[0]
print('    numeric ∫p dV =',w1+w2)
# (4) equal work without stopper
r=sp.Rational(1,32)
WA=lambda VA1: VA1*p1/(a-1)*(1-r**((a-1)/a))
WB=lambda VB1,g: VB1*p1/(g-1)*(1-r**((g-1)/g))
x=sp.symbols('x',positive=True)  # VA1/VB1
sol=sp.solve(sp.Eq(WA(x),WB(1,b)),x)[0]; print('(4) VA1/VB1=',sp.nsimplify(sol),float(sol),' check form',float(sp.Rational(20,9)*(1-2**sp.Rational(-10,7))))
print('    WA coef',sp.simplify(WA(1)/p1),' WB coef',float(WB(1,b)/p1))
# (5) isothermal B
WBiso=p1*sp.log(32)
sol2=sp.solve(sp.Eq(WA(x),WBiso),x)[0]; print('(5) VA1/VB1 iso =',sp.simplify(sol2),float(sol2))
g=sp.symbols('g',positive=True)
print('    limit g->1 of WB:',sp.limit(WB(1,g),g,1))
# monotonic in gamma check
print('    WB(gamma) for 1.01,1.4,1.67:',[float(WB(1,sp.nsimplify(gg))/p1) for gg in [1.01,1.4,5/3]])

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
from scipy.optimize import brentq
_ad=lambda pp,gm: brentq(lambda x: pp*x**gm-1,1e-3,1e3,xtol=1e-14,rtol=1e-14)          # pV^γ=p1V1^γ を数値で解く（p1=V1=1）
_ps=brentq(lambda pp: _ad(pp,7/5)-2,1e-3,1,xtol=1e-14,rtol=1e-14)                      # B の体積が 2V1 になる圧力
_w=lambda gm: quad(lambda x: x**-gm,1,_ad(1/32,gm))[0]                                 # 1つの気体がする仕事 ∫p dV
_wi=quad(lambda x: 1/x,1,32)[0]                                                       # 温度一定（p1/32 で体積32倍）
check(__file__, [('1','V_A',lambda s:s[V1]*_ad(s[p]/s[p1],5/3)), ('1','V_B',lambda s:s[V1]*_ad(s[p]/s[p1],7/5)),
                 ('2','p_s',lambda s:s[p1]*_ps), ('2','Aの体積',lambda s:s[V1]*_ad(_ps,5/3)),
                 ('3','Aの体積',lambda s:s[V1]*_ad(1/32,5/3)), ('3','仕事',lambda s:s[p1]*s[V1]*(w1+w2)),
                 ('4','V_A1/V_B1',_w(7/5)/_w(5/3)), ('5','V_A1/V_B1',_wi/_w(5/3))],
      vals=[{p1:1.3e5,V1:.021,p:.71e5},{p1:2.9e5,V1:.0043,p:1.9e5}])
assert _ok(Wtot.subs({p1:1,V1:1}),w1+w2)
assert all(_ad(_q,7/5)>1 for _q in (.9,.6,.4)) and 1/32<_ps       # B は膨張する（D は左へ）。S に着いた後は A の圧力の方が低い
# (5) の記述：比熱比 γ の式が ∫p dV と合い、γ→1 で log32 に近づく
_gf=lambda gm: (1-32**(-(gm-1)/gm))/(gm-1)
_tex=[*[(f'5 式 γ={_g}',_w(_g),_gf(_g),[{}]) for _g in (1.2,1.4,1.6)], ('5 極限',sp.limit(WB(1,g)/p1,g,1),sp.log(32),[{}])]
for _n,_c,_f,_vs in _tex:                # 名前、計算、答え、値の組
    for _s in _vs: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
assert _ok(_gf(1+1e-7),_wi)
print('PHY-THD-026：記述欄の式',len(_tex),'個と一致')
