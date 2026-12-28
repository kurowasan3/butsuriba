import sympy as sp
C,C0,CY,Q,q0=sp.symbols('C C_0 C_Y Q q_0',positive=True)
VE,VY=sp.symbols('V_E V_Y')
# nodes: E (charge -q0), Y (charge Q); G ground
eqs=[sp.Eq(C*(VE-VY)+C0*VE,-q0), sp.Eq(C*(VY-VE)+CY*VY,Q)]
s=sp.solve(eqs,[VE,VY])
qL=sp.simplify(C0*s[VE]); print('q_L(C)=',sp.factor(qL))
print('C at close:',sp.solve(sp.Eq(qL,0),C))
print('C->oo:',sp.limit(qL,C,sp.oo))
print('C=0:',qL.subs(C,0))
print('dqL/dC:',sp.factor(sp.diff(qL,C)))
# grounding at C1
C1=sp.symbols('C_1',positive=True)
VYg=Q/(C1+CY); qE=C1*(0-VYg)
print('E charge after grounding:',sp.simplify(qE))
# flow through S: change of E charge
print('flow into E:',sp.factor(qE-(-q0)))
print('zero flow at:',sp.solve(sp.Eq(qE,-q0),C1))
# then Y removed: leaf charge = qE (all on L side, C->0)
import random
ok=True
for _ in range(2000):
    Qv=random.uniform(1,5); q0v=random.uniform(0.05,0.95)*Qv; CYv=random.uniform(0.1,3); C1v=random.uniform(0,20)
    Cs=CYv*q0v/(Qv-q0v)
    if abs(C1v-Cs)<1e-6: continue
    ok &= ((C1v*Qv/(C1v+CYv)>q0v)==(C1v>Cs))
print('final |qL|>q0 iff C1>C* :',ok)
# Case A of book check: initial neutral, CY->0 limit gives q_L->Q
sA=sp.solve([sp.Eq(C*(VE-VY)+C0*VE,0), sp.Eq(C*(VY-VE)+CY*VY,Q)],[VE,VY])
print('neutral case qL:',sp.factor(C0*sA[VE]))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{C:1.37,C0:.62,CY:.45,Q:2.9,q0:1.3,C1:.83}, {C:.29,C0:1.9,CY:1.15,Q:1.7,q0:.6,C1:.21}]
import numpy as np
def _solve(c,v,qE,qY,closed=False):      # 節点の電気量の式を数で解く。S を閉じたら V_E=0（E の電気量は未知）
    if closed:
        VY_=qY/(c+v[CY]); return 0., VY_, c*(0-VY_)
    e_,y_=np.linalg.solve([[c+v[C0],-c],[-c,c+v[CY]]],[qE,qY]); return e_, y_, qE
def _close(v):                           # Y を遠くから近づけて q_L の符号が変わる C（1回だけ）
    g=np.geomspace(1e-4,1e6,4001); s_=[_solve(c,v,-v[q0],v[Q])[0] for c in g]
    h=[i for i in range(4000) if s_[i]*s_[i+1]<0]; assert len(h)==1 and all(np.diff(s_)>0)
    from scipy.optimize import brentq
    return brentq(lambda c:_solve(c,v,-v[q0],v[Q])[0],g[h[0]],g[h[0]+1],xtol=1e-14)
_gE=lambda v,c: _solve(c,v,None,v[Q],True)[2]                 # 接地中の E の電気量
_far=lambda v,c: v[C0]*_solve(0.,v,_gE(v,c),v[Q])[0]          # S を開いて Y を遠ざけた後の q_L
_lim=sp.limit(C0*sp.solve([sp.Eq(CY*VY+C0*VE,Q-q0),sp.Eq(VE,VY)],[VE,VY])[VE],C,sp.oo)   # C→∞：Y と E は等電位
check(__file__, [('1','q_L',lambda v:v[C0]*_solve(v[C],v,-v[q0],v[Q])[0]), ('2','C^*',_close), ('2',2,_lim),
                 ('3',1,lambda v:_gE(v,v[C1])+v[q0]), ('4','q_L',lambda v:_far(v,v[C1]))], vals=_vals)
def _c1(v):                              # 最後の開きが初めと同じになる C1 を走査で探す（1つだけ、大きい側で開きが大）
    from scipy.optimize import brentq
    f=lambda c: abs(_far(v,c))-v[q0]; g=np.geomspace(1e-4,1e6,4001); s_=[f(c) for c in g]
    h=[i for i in range(4000) if s_[i]*s_[i+1]<0]; assert len(h)==1 and s_[0]<0<s_[-1]
    return brentq(f,g[h[0]],g[h[0]+1],xtol=1e-14)
_tex=[('4 C1の境',_c1,q0*CY/(Q-q0))]
for _n,_a,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _v in _vals: assert _ok(_f.subs(_v),_a(_v)), _n
for _v in _vals:
    assert _ok(_v[C0]*_solve(1e9,_v,-_v[q0],_v[Q])[0],_lim.subs(_v)) and _far(_v,_v[C1])<0
    assert abs(_gE(_v,_close(_v))+_v[q0])<1e-9                # はくが閉じた瞬間の接地では電荷が動かない
assert ok
