import sympy as sp, numpy as np
M,m,mu,V,r=sp.symbols('M m mu V r',positive=True)
v=V*2*M/(M+mu)*2*mu/(mu+m)
crit=sp.solve(sp.diff(v,mu),mu); print('crit',crit)
print('vmax',sp.simplify(v.subs(mu,sp.sqrt(M*m))))
# chain simulation with event-driven 1D elastic collisions
def chain(masses,V0=1.0,gap=1.0):
    n=len(masses); x=np.arange(n)*gap; u=np.zeros(n); u[0]=V0; t=0; cnt=0
    while True:
        best=None
        for i in range(n-1):
            du=u[i]-u[i+1]
            if du>1e-14:
                dt=(x[i+1]-x[i])/du
                if best is None or dt<best[0]: best=(dt,i)
        if best is None: break
        dt,i=best; x+=u*dt; t+=dt; cnt+=1
        m1,m2=masses[i],masses[i+1]; u1,u2=u[i],u[i+1]
        u[i]=((m1-m2)*u1+2*m2*u2)/(m1+m2); u[i+1]=((m2-m1)*u2+2*m1*u1)/(m1+m2)
        x[i+1]+=1e-12
    return u[-1],cnt
for N in [1,2,3,10,100,1000]:
    ms=[4*(0.25)**(k/N) for k in range(N+1)]
    uN,c=chain(ms); print(N,uN,(2/(1+0.25**(1/N)))**N,'collisions',c)
print('limit',sp.limit((2/(1+sp.Rational(1,4)**(1/sp.Symbol('N',positive=True))))**sp.Symbol('N',positive=True),sp.Symbol('N',positive=True),sp.oo))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_c=[q for q in crit if q.subs({M:4,m:1})>0]; assert len(_c)==1
_v=v.subs(mu,_c[0]); assert sp.diff(v,mu,2).subs(mu,_c[0]).subs({M:4,m:1,V:1})<0   # 極大
_u=lambda N: chain([4*0.25**(k/N) for k in range(N+1)])   # M=4m
_n=sp.Symbol('n',positive=True); _lim=sp.limit((2/(1+sp.Rational(1,4)**(1/_n)))**_n,_n,sp.oo)
check(__file__, [('1','μ',_c[0]), ('1','最大の速さ',_v), ('4',1,_u(1)[0]**2/4), ('4',2,_u(2)[0]**2/4), ('4',3,_lim**2/4)],
      vals=[{M:3.7,m:.8,V:2.3}, {M:9.1,m:2.6,V:.7}])
# (2)(3)(4) の記述の式：衝突の回数は N 回、v_N=(2/(1+r))^N V、極限は 2V。右の球の速さは左の球の 2/(1-r) 倍
for N in (1,2,3,10,300):
    _w,_k=_u(N); assert _k==N and _ok(_w,(2/(1+.25**(1/N)))**N,1e-9)
assert _lim==2 and _ok(_u(300)[0],2,2e-3)
_a,_b=sp.symbols('_a _b')
_s=[q for q in sp.solve([M*_a+M*r*_b-M*V, _b-_a-V],[_a,_b],dict=True)][0]; assert sp.simplify(_s[_b]/_s[_a]-2/(1-r))==0
