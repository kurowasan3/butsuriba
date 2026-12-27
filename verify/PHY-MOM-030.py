# Q059-1: hovering power from momentum flux, scaling
import sympy as sp
M,g,rho,A,w,k,beta=sp.symbols('M g rho A w k beta',positive=True)
wsol=sp.solve(sp.Eq(rho*A*w*w,M*g),w)[0]
P=sp.simplify(sp.Rational(1,2)*rho*A*w*wsol**2).subs(w,wsol)
P=sp.simplify(P); print('w',wsol,' P',P)
# alternative: P = (1/2) thrust * w
print('check P=Mg w/2:',sp.simplify(P-M*g*wsol/2))
Pk=P.subs({M:M*k**3,A:A*k**2}); r=sp.simplify(Pk/P); print('ratio',r, ' k=1/2:',sp.N(r.subs(k,sp.Rational(1,2))), 1/sp.N(r.subs(k,sp.Rational(1,2))))
kmax=sp.solve(sp.Eq(beta*k**3,r),k); print('kmax',kmax, [sp.N(v.subs(beta,1.5)) for v in kmax])
# altitude: rho'=0.70 rho, max mass M' with power beta*P
Mp=sp.symbols('Mp',positive=True)
eq=sp.Eq(P.subs({M:Mp,rho:sp.Rational(7,10)*rho}),beta*P)
s=sp.solve(eq,Mp)[0]; print('Mp/M',sp.simplify(s/M), sp.N((s/M).subs(beta,1.5)))

# 登録した答えとの照合（比べられる欄が無いので、答えの式・数値と assert で比べる）
_n={M:2.7,g:9.8,rho:1.2,A:3.4}
_ok=lambda a,b,t=1e-9: abs(float(a)-float(b))<=t*abs(float(b))
assert _ok(wsol.subs(_n),(2.7*9.8/(1.2*3.4))**.5) and _ok(P.subs(_n),(2.7*9.8)**1.5/(2*(1.2*3.4)**.5))
assert sp.simplify(r-k**sp.Rational(7,2))==0 and round(float(r.subs(k,.5)),3)==.088
_k=[float(q.subs(beta,1.5)) for q in kmax if q!=0]; assert len(_k)==1 and _ok(_k[0],2.25)
assert float((r-beta*k**3).subs({beta:1.5,k:2.2}))<0<float((r-beta*k**3).subs({beta:1.5,k:2.3}))   # k が小さい側でホバリングできる
assert round(float((s/M).subs(beta,1.5))-1,2)==.16
