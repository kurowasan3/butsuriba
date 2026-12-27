import sympy as sp
m,M,u,w=sp.symbols('m M u w',positive=True)
def state(vcar):
    Vp=-m*vcar/M   # platform velocity (ice frame)
    return vcar,Vp
def K(vc,vp,shift=0):
    return m*(vc+shift)**2/2+M*(vp+shift)**2/2
c0,p0=state(0); c1,p1=state(u); c2,p2=state(2*u)
E1=sp.simplify(K(c1,p1)-K(c0,p0)); E2=sp.simplify(K(c2,p2)-K(c1,p1))
print('E1',sp.factor(E1),'E2',sp.factor(E2),'ratio',sp.simplify(E2/E1))
# observer moving at -w (velocities shift by +w)
dKc=sp.expand(m*(c2+w)**2/2-m*(c1+w)**2/2); dKp=sp.expand(M*(p2+w)**2/2-M*(p1+w)**2/2)
print('dKcar',dKc,' dKplat',dKp,' sum-E2',sp.simplify(dKc+dKp-E2))
print('limit dKplat M->oo',sp.limit(dKp,M,sp.oo),' ice frame',sp.limit(M*p2**2/2-M*p1**2/2,M,sp.oo))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_inf=lambda q: sp.limit(q,M,sp.oo)
check(__file__, [('1','E_1',E1), ('2','E_2',E2), ('2','E_2/E_1',sp.simplify(E2/E1)), ('3',1,dKc), ('3',2,dKp), ('4',1,_inf(M*p2**2/2-M*p1**2/2)), ('4',2,_inf(dKp))],
      vals=[{m:1.3,M:4.7,u:2.1,w:.8}, {m:.62,M:1.9,u:.9,w:3.4}])
assert sp.simplify(dKc+dKp-E2)==0
