# PHY-NEW-029: てこにつるしたおもり P と棒に固定した小球 Q（運動方程式で解き直す）
import sympy as sp, sys, pathlib
M,m,L,x,g,h,a,T,F=sp.symbols('M m L x g h a T F',positive=True)
# P: M a = T - M g（上向き正），Q: m (x/L) a = m g - F（下向き正），軽い棒: T L = F x
sol=sp.solve([sp.Eq(M*a,T-M*g),sp.Eq(m*x/L*a,m*g-F),sp.Eq(T*L,F*x)],[a,T,F],dict=True)[0]
A=sp.simplify(sol[a]); v=sp.sqrt(2*A*h)
x0=sp.solve(sp.Eq(A,0),x)[0]
# (3) m=8M で a を最大にする x
A8=A.subs(m,8*M); xs=[s for s in sp.solve(sp.diff(A8,x),x) if s.is_positive]
assert len(xs)==1; xopt=xs[0]
assert sp.simplify(sp.diff(A8,x,2).subs(x,xopt))<0
v3=sp.sqrt(2*A8.subs(x,xopt)*h)
s8={k:sp.simplify(vv.subs(m,8*M).subs(x,xopt)) for k,vv in sol.items()}
N=s8[T]+s8[F]
v5=sp.sqrt(2*A8.subs(x,2*L)*h)
print(x0,xopt,sp.simplify(v3),s8,N,sp.simplify(v5))
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
from anscheck import check
vals=[{M:1.3,m:7.1,L:0.8,x:0.9,g:9.8,h:0.05},{M:0.4,m:3.0,L:1.7,x:2.5,g:9.8,h:0.11}]
check(__file__,[('1','x',x0),('2','v',v),('3','x',xopt),('3','v',v3),('4','加速度の大きさ',s8[a]),('4','T',s8[T]),('4','N',N),('5','v',v5)],vals=vals)
