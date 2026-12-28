# J147-1 検証: ボーア模型の対応原理
import sympy as sp
k,e,m,h,n,r,v=sp.symbols('k0 e m h n r v',positive=True)
sol=sp.solve([sp.Eq(m*v**2/r,k*e**2/r**2),sp.Eq(m*v*r,n*h/(2*sp.pi))],[r,v],dict=True)[0]
rn,vn=sol[r],sol[v]; fn=sp.simplify(vn/(2*sp.pi*rn)); print('r_n',rn,' f_n',fn)
En=sp.simplify(sp.Rational(1,2)*m*vn**2-k*e**2/rn); print('E_n',En)
nu=sp.simplify((En-En.subs(n,n-1))/h); print('nu',sp.factor(nu))
ratio=sp.simplify(nu/fn); print('nu/f_n',sp.factor(ratio),' limit',sp.limit(ratio,n,sp.oo))
print('nu/f_{n-1}',sp.factor(sp.simplify(nu/fn.subs(n,n-1))))
nu2=sp.simplify((En-En.subs(n,n-2))/h); print('n->n-2 / f_n limit',sp.limit(nu2/fn,n,sp.oo))
print('ratio-1 =',sp.factor(sp.simplify(ratio-1)))
N=next(N for N in range(2,1000) if float(ratio.subs(n,N))-1<0.01); print('min n for <1%:',N, float(ratio.subs(n,N-1))-1, float(ratio.subs(n,N))-1)
R=1.10e7; inv=R*(1/109**2-1/110**2); print('lambda(110->109)=',1/inv)
# 古典的な周回振動数から見積もった波長
c=3.0e8; f110=2*R*c/110**3; print('lambda from f_110 =',c/f110)

# ---- new (5): f_n = 2Rc/n^3, dE/dx = h f, nu = integral of f ----
Rc=sp.simplify(nu/((1/(n-1)**2-1/n**2)))
print('Rc =',Rc,'  f_n - 2Rc/n^3 =',sp.simplify(fn-2*Rc/n**3),'  E_n + R h c/n^2 =',sp.simplify(En+Rc*h/n**2))
x,K=sp.symbols('x k',positive=True)
Ex=-Rc*h/x**2; fx=2*Rc/x**3
print('dE/dx - h f =',sp.simplify(sp.diff(Ex,x)-h*fx))
print('int_{n-1}^n f - nu =',sp.simplify(sp.integrate(fx,(x,n-1,n))-nu))
nuk=sp.integrate(fx,(x,n-K,n)); print('nu_k/f_n as n->oo:',sp.limit(sp.simplify(nuk/fn),n,sp.oo))
print('check n->n-2 equals integral:',sp.simplify(nuk.subs(K,2)-nu2))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
def _cmp(tab):                           # 記述欄の式・数値：名前、計算、答え、値の組
    for nm,c,w,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_)), nm
_r21=sp.limit(sp.simplify(nu2/fn),n,sp.oo); _rk=sp.simplify((En-En.subs(n,n-K))/h/fn)          # n→n-k の振動数 / f_n（準位の差から）
_rat=sp.lambdify(n,ratio-1); _Nm=max(q for q in range(2,20000) if _rat(q)>=.01)+1            # これより先ではずっと 1% 未満
assert _Nm==min(q for q in range(2,20000) if _rat(q)<.01)
print('最小の n',_Nm,' ずれ',_rat(_Nm-1),_rat(_Nm))
_vs=[{k:1.3,e:.83,m:.71,h:1.9,n:5,K:2},{k:.57,e:1.21,m:2.3,h:.77,n:9,K:3}]
_ch=[{**{('k_0' if q==k else q):w for q,w in s.items()}} for s in _vs]
check(__file__, [('1','r_n',rn.subs(k,sp.Symbol('k_0'))), ('1','f_n',fn.subs(k,sp.Symbol('k_0'))), ('3','ν/f_n',ratio), ('3','極限',sp.limit(ratio,n,sp.oo)), ('3','最小の n',_Nm), ('4',1,_r21), ('5','(iii) f_n の何倍か',sp.limit(_rk,n,sp.oo))], vals=_ch)
_R=sp.symbols('R_c',positive=True); _Rc=sp.simplify(-En*n**2/h)            # E_n=-Rhc/n^2 から決めた Rc
_nuI=_Rc*(1/(n-1)**2-1/n**2)
_tab=[('2 ν',nu,2*sp.pi**2*k**2*m*e**4/h**3*(2*n-1)/(n**2*(n-1)**2),_vs), ('2 ν/f_n',nu/fn,n*(2*n-1)/(2*(n-1)**2),_vs), ('2 ν/f_{n-1}',nu/fn.subs(n,n-1),(n-1)*(2*n-1)/(2*n**2),_vs),
      ('5 Rc',_Rc,2*sp.pi**2*k**2*m*e**4/h**3,_vs), ('5 f_n',fn/_Rc,2/n**3,_vs), ('5 (i) dE/dx',sp.diff(-_R*h/x**2,x),2*_R*h/x**3,[{_R:1.7,h:.9,x:2.3},{_R:.6,h:2.1,x:5.7}]),
      ('5 (ii) 積分',sp.integrate(2*_Rc/x**3,(x,n-1,n)),_nuI,_vs), ('5 (ii) ν',nu,_nuI,_vs), ('5 (iii) 積分',(En-En.subs(n,n-K))/h,sp.integrate(2*_Rc/x**3,(x,n-K,n)),_vs)]
_cmp(_tab)
for _q in range(2,400): assert float((nu/fn).subs(n,_q))>1>float((nu/fn.subs(n,n-1)).subs(n,_q))   # f_n<ν<f_{n-1}
print('PHY-NUC-015：答えの式',len(_tab),'個と一致')
