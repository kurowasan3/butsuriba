# PHY-MOM-044: 弾丸の貫通。SymPy で連立方程式を直接解き，エネルギーは差で計算
import sympy as sp, sys, pathlib
m,M,v0,k,e,g=sp.symbols('m M v_0 k e g',positive=True)
V,v1=sp.symbols('V v1')
s=sp.solve([sp.Eq(m*v0,m*v1+M*V),sp.Eq(v1-V,k*v0)],[V,v1],dict=True)[0]
Q=sp.simplify(m*v0**2/2-m*s[v1]**2/2-M*s[V]**2/2)
# はね返り: V'-v1'=e v0
sb=sp.solve([sp.Eq(m*v0,m*v1+M*V),sp.Eq(V-v1,e*v0)],[V,v1],dict=True)[0]
Qb=sp.simplify(m*v0**2/2-m*sb[v1]**2/2-M*sb[V]**2/2)
esol=[r for r in sp.solve(sp.Eq(Qb,Q),e) if r.subs(k,sp.Rational(1,3)).is_positive][0]
ratio=sp.simplify((sb[V].subs(e,esol)/s[V])**2)
num={m:1,M:9,v0:40,k:sp.Rational(1,2),g:sp.Rational(98,10)}
Vn=s[V].subs(num); Hn=(Vn**2/(2*num[g])); frac=(Q/(m*v0**2/2)).subs(num)
e5=sp.symbols('e5')
s5=sp.solve([sp.Eq(m*v0,m*v1+M*V),sp.Eq(V-v1,e5*v0)],[V,v1],dict=True)[0]
# e=-1 で素通り，e<-1 で Q<0
Q5=sp.simplify(m*v0**2/2-m*s5[v1]**2/2-M*s5[V]**2/2)
assert sp.simplify(Q5.subs(e5,-1))==0 and (Q5.subs({e5:-1.2,m:1,M:2,v0:3}))<0
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
from anscheck import check
vals=[{m:0.01,M:0.5,v0:300,k:0.3,'e':0.4,g:9.8},{m:0.2,M:0.7,v0:20,k:0.65,'e':-0.35,g:9.8}]
exact=[('1','V',s[V]),('1','v_1',s[v1]),('2','Q',Q),('3','e',esol),('3','高さの比',ratio),('5','V',s5[V].subs(e5,sp.Symbol('e')))]
check(__file__,exact,vals=vals,tol=1e-9,skip={('4','V'):'下',('4','高さ'):'下',('4','割合'):'下'})
check(__file__,[('4','V',Vn),('4','高さ',Hn),('4','割合',frac)],tol=2.5e-2,skip={(a,b):'上で比べた' for a,b,_ in exact})
