# O20163-1 Otto cycle vs cycle with full expansion to initial pressure (monatomic)
import sympy as sp, numpy as np
from scipy.integrate import quad
r,al,p0,V0=sp.symbols('r alpha p0 V0',positive=True)
g=sp.Rational(5,3)
VA=V0; pA=p0; VB=V0/r; pB=p0*r**g; pC=al*pB; VC=VB
pD=pC*(VC/VA)**g
VF=VC*(pC/pA)**(1/g)
print("pD/pA=",sp.simplify(pD/pA),"  VF/VA=",sp.simplify(VF/VA))
Qin=sp.Rational(3,2)*VB*(pC-pB)
QoutOtto=sp.Rational(3,2)*VA*(pD-pA)
QoutC=sp.Rational(5,2)*pA*(VF-VA)
ea=sp.simplify(1-QoutOtto/Qin); ec=sp.simplify(1-QoutC/Qin)
print("ea=",ea); print("ec=",ec)
print("ec target check:",sp.simplify(ec-(1-sp.Rational(5,3)*r**sp.Rational(-2,3)*(al**sp.Rational(3,5)-1)/(al-1))))
# numeric with integration of p dV for cycle c
def work_c(rv,av):
    p0n=1;V0n=1;VBn=V0n/rv;pBn=p0n*rv**(5/3);pCn=av*pBn;VFn=VBn*(pCn/p0n)**(3/5)
    Wcomp=quad(lambda V:p0n*(V0n/V)**(5/3),V0n,VBn)[0]
    Wexp=quad(lambda V:pCn*(VBn/V)**(5/3),VBn,VFn)[0]
    Wiso=p0n*(V0n-VFn)
    Q=1.5*VBn*(pCn-pBn)
    return (Wcomp+Wexp+Wiso)/Q
for rv,av in [(4,2),(8,3),(2,1.5)]:
    print(rv,av,work_c(rv,av), float(ec.subs({r:rv,al:av})), float(ea.subs({r:rv})))
# subcycle A->D->F->A work positive: W = Q_AD - Q_FA
W_sub=sp.simplify(QoutOtto-QoutC)
print("Wsub=",W_sub)
x=sp.symbols('x',positive=True)
f=x-1-sp.Rational(5,3)*(x**sp.Rational(3,5)-1)
print("f(1)=",f.subs(x,1)," f'(1)=",sp.diff(f,x).subs(x,1)," f''=",sp.simplify(sp.diff(f,x,2)))
print("limit alpha->1 of ratio:",sp.limit((al**sp.Rational(3,5)-1)/(al-1),al,1))
# numbers r=8, alpha=32  -> alpha^(3/5)=8
print("r=8,alpha=32: ea=",ea.subs(r,8)," ec=",sp.nsimplify(ec.subs({r:8,al:32})), " VF/VA=",sp.simplify((VF/VA).subs(al,32)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
def _cmp(tab):                           # 名前、計算、答え、値の組
    for nm,c,w,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_)), nm
_n5={r:8,al:32}
check(__file__, [('1','p_D/p_A',pD/pA), ('1','V_F/V_A',VF/VA), ('2','e_a',1-QoutOtto/Qin), ('3','e_c',1-QoutC/Qin),
                 ('5','e_a',(1-QoutOtto/Qin).subs(_n5)), ('5','e_c',(1-QoutC/Qin).subs(_n5)), ('5','V_F/V_A',(VF/VA).subs(_n5))],
      vals=[{r:5.3,al:2.7,p0:1.4,V0:.6},{r:2.9,al:7.1,p0:.8,V0:1.7}])
for _r,_a in [(4,2),(8,3),(2,1.5),(8,32)]: assert _ok(work_c(_r,_a),(1-QoutC/Qin).subs({r:_r,al:_a,p0:1,V0:1}),1e-7)   # p dV の数値積分
for _a in (1.01,1.5,3,32,500):           # A→D→F→A の正味の仕事（D→F は断熱線）は正、e_c>e_a
    _s={r:4,al:_a,p0:1,V0:1}; _vf=float(VF.subs(_s)); _wd=quad(lambda V:float(pD.subs(_s))*V**(-5/3),1,_vf)[0]-(_vf-1)
    assert _wd>0 and _ok(_wd,(QoutOtto-QoutC).subs(_s),1e-6) and ec.subs(_s)>ea.subs(_s)
# (5) α→1：比の極限 3/5、e_c は e_a に一致し、部分サイクルの面積/加熱量は 0 に
_cmp([('5 比の極限',sp.limit((VF/VA-1).subs({V0:1,p0:1,r:2}).simplify()/(al-1),al,1),sp.Rational(3,5),[{}]),
      ('5 e_c の極限',sp.limit(ec,al,1),1-r**sp.Rational(-2,3),[{r:5.3},{r:2.9}]), ('5 e_c の極限=e_a',sp.limit(ec,al,1),ea,[{r:5.3},{r:2.9}])])
_ar=[float((W_sub/Qin).subs({r:4,p0:1,V0:1}).subs(al,1+sp.Rational(1,10**_i))) for _i in (2,3,4)]; assert all(5<_ar[_i]/_ar[_i+1]<15 for _i in (0,1))   # 面積は2次、加熱量は1次
