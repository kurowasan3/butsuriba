# PHY-ENG-016: 自然換気。未知数 (圧力差 Δp0, v1, v2) の連立方程式を SymPy で解く
import sympy as sp, sys, pathlib
A1,A2,g,h,T0,T,r0,dp,v1,v2,z=sp.symbols('A1 A2 g h T0 T rho0 dp v1 v2 z',positive=True)
rho=r0*T0/T
eqs=[sp.Eq(dp,r0*v1**2/2), sp.Eq((rho-r0)*g*h+dp, -r0*v2**2/2+0) ]
# 上の開口部: p_i(h)-p_o(h) = -(dp - (r0-rho) g h) = r0 v2^2/2
eqs=[sp.Eq(dp,r0*v1**2/2), sp.Eq((r0-rho)*g*h-dp, r0*v2**2/2), sp.Eq(A1*v1,A2*v2)]
s=sp.solve(eqs,[dp,v1,v2],dict=True)
s=[x for x in s if all(x[k].subs({A1:1,A2:2,g:9.8,h:3,T0:280,T:300,r0:1.2}).is_positive for k in (v1,v2))][0]
zn=sp.solve(sp.Eq(s[dp]-(r0-rho)*g*z,0),z)[0]
print(sp.simplify(s[v1]),sp.simplify(zn))
num={A1:0.1,A2:0.1,g:9.8,h:5.0,T0:288,T:294,r0:1.2}
v1n=float(s[v1].subs(num)); P=1.2*0.1*v1n*1.0e3*6
# (5) 出力2倍: P = c r0 A1 v1(ΔT) ΔT, 分母の T を固定して数値で解く
dT=sp.symbols('dT',positive=True)
Pf=lambda d: 1.0e3*1.2*0.1*float(sp.sqrt(2*9.8*5*d/294)/sp.sqrt(2))*d
from scipy.optimize import brentq
d2=brentq(lambda d:Pf(d)-2*Pf(6),1,50)
ratioT=d2/6; ratioQ=(d2/6)**0.5
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
from anscheck import check
vals=[{A1:0.3,A2:0.7,g:9.8,h:4.0,T0:280,T:300,'rho_0':1.2},{A1:1.1,A2:0.5,g:9.8,h:7.0,T0:270,T:310,'rho_0':1.3}]
check(__file__,[('1','ρ',rho.subs(r0,sp.Symbol('rho_0'))),('2','v_1',s[v1]),('3','z',zn),('4','v_1',v1n),('4','P',P),('5','換気量の比',ratioQ),('5','温度差の比',ratioT)],vals=vals,tol=1e-6)
