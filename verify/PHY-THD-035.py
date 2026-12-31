# 改題（2026-12-30）：2室 A（加熱）・B（熱源に接して等温 or 断熱）。圧力等しい準静的過程を数値積分
import sympy as sp, numpy as np
from scipy.integrate import quad
R,T0,p0,V0=sp.symbols('R T_0 p_0 V_0',positive=True)
def run(isothermal,Rv=1.0,T0v=1.0,V0v=1.0):
    VA=1.5*V0v; VB=2*V0v-VA
    if isothermal: pB=lambda vb:Rv*T0v/vb; TB=T0v
    else: pB=lambda vb:(Rv*T0v/V0v)*(V0v/vb)**(5/3); TB=pB(VB)*VB/Rv
    p=pB(VB); TA=p*VA/Rv
    W=quad(lambda va:pB(2*V0v-va),V0v,VA)[0]     # A のした仕事＝B のされた仕事
    QB=W if isothermal else 0.0                  # 等温なら B の放熱＝された仕事
    Q=1.5*Rv*(TA-T0v)+W
    return p,TA,QB,Q,TB
p_i,TA_i,QB_i,Q_i,_=run(True); p_a,TA_a,_,Q_a,TB_a=run(False)
assert abs(p_i-2)<1e-12 and abs(TA_i-3)<1e-12 and abs(QB_i-np.log(2))<1e-10
assert abs(Q_a-(1.5*(TA_a-1)+1.5*(TB_a-1)))<1e-9    # 断熱：熱はすべて内部エネルギーに
assert Q_a>Q_i
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{R:8.31,T0:300.,V0:0.02,p0:8.31*300/0.02},{R:1.3,T0:0.7,V0:2.2,p0:1.3*0.7/2.2}]
RT=lambda v:v[R]*v[T0]
check(__file__,[('1','p',lambda v:p_i*v[p0]),('1','T_A',lambda v:TA_i*v[T0]),('2','Q_B',lambda v:QB_i*RT(v)),('2','Q',lambda v:Q_i*RT(v)),
 ('3','Aの体積',V0),('3','熱源が受け取った熱量',lambda v:Q_i*RT(v)),
 ("4","p'",lambda v:p_a*v[p0]),("4","T_A'",lambda v:TA_a*v[T0]),("4","Q'",lambda v:Q_a*RT(v))],vals=vals,tol=1e-8)
