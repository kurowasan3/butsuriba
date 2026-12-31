# PHY-ENG-019: 2つの風船。数値で最大・平衡・安定性を確かめる
import numpy as np, sympy as sp, sys, pathlib
from scipy.optimize import minimize_scalar, brentq
K,r0=sp.symbols('K r_0',positive=True)
Kv,rv=2.3,0.07
dp=lambda r: Kv*(r-rv)/r**2
res=minimize_scalar(lambda r:-dp(r),bounds=(rv,10*rv),method='bounded',options={'xatol':1e-12})
rm,pm=res.x,dp(res.x)
# (4) 体積一定のもとで，A を大きくして dp が等しくなる点を探す
R3=243/16*rv**3
def diff(rA):
    rB=(2*R3-rA**3)**(1/3); return dp(rA)-dp(rB)
rA=brentq(diff,R3**(1/3)*1.0001,(2*R3)**(1/3)*0.9999); rB=(2*R3-rA**3)**(1/3)
# 解がただ1つ（R より大きい側）であることを格子で確認
grid=np.linspace(R3**(1/3)*1.0001,(2*R3)**(1/3)*0.9999,20000); sgn=np.sign([diff(x) for x in grid])
assert (np.diff(sgn)!=0).sum()==1
# (5) 数値微分で B→A に dV 移したときの変化
V=lambda r:4/3*np.pi*r**3; rofV=lambda v:(3*v/(4*np.pi))**(1/3)
dV=1e-9*V(rA)
dpA=dp(rofV(V(rA)+dV))-dp(rA); dpB=dp(rofV(V(rB)-dV))-dp(rB)
ratio=dpB/dpA
assert dpA<0 and dpB<0 and dp(rofV(V(rA)+dV))>dp(rofV(V(rB)-dV))   # A の方が高圧 → 戻る
# (3) 同じ半径 R>2r0 は不安定
Rr=R3**(1/3); assert dp(Rr+1e-6)<dp(Rr-1e-6)
print(rm/rv,pm*rv/Kv,rA/rv,rB/rv,ratio)
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
from anscheck import check
check(__file__,[('1','半径',rm),('1','Δp の最大値',pm),('4','r_A',rA),('4','r_B',rB),('5','比',ratio)],vals={K:Kv,r0:rv},tol=1e-5)
