# PHY-GRV-033：自由落下時間とジーンズ質量
# 落下時間は dr/dt=-sqrt(2GM'(1/r-1/r0)) の数値積分で（細い楕円は使わない），M_J は不等式を SymPy で解いて出す
import sys, pathlib, math
import sympy as sp
from scipy.integrate import quad
def fall(r0, GM):
    f = lambda u: 2*r0*math.sin(u)*math.cos(u)/math.sqrt(2*GM*(1/(r0*math.sin(u)**2) - 1/r0))
    return quad(f, 1e-9, math.pi/2, epsabs=0, epsrel=1e-12)[0]
def tff_MR(v): return fall(v['R_0'], v['G']*v['M'])
def tff_rho(v):                       # 半径 0.37 の内側の層で（内側の質量だけの引力）
    r = 0.37; return fall(r, v['G']*4/3*math.pi*r**3*v['rho_0'])
assert abs(fall(0.37, 4/3*math.pi*0.37**3) / fall(2.9, 4/3*math.pi*2.9**3) - 1) < 1e-9   # 層によらない
t3 = float(f"{math.sqrt(3*3.14/(32*6.7e-11*1.0e-17)):.2g}")
k, T, G, m, rho, M = sp.symbols('k T G m rho M', positive=True)
R = (3*M/(4*sp.pi*rho))**sp.Rational(1, 3)
MJ = sp.solve(sp.Eq(sp.Rational(3, 5)*G*M**2/R, 2*sp.Rational(3, 2)*(M/m)*k*T), M)[0]
n5 = sp.simplify(MJ/MJ.subs(rho, 64*rho))              # 等温で密度 64 倍
C = sp.symbols('C', positive=True)
expo = sp.simplify(sp.log(MJ.subs(T, C*rho**sp.Rational(2, 3))/MJ.subs(T, C).subs(rho, 1)).expand(force=True).diff(rho)*rho)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [dict(G=1.3, M=2.1, R_0=0.8, rho_0=0.9, k=1.1, T=2.3, m=0.4, rho=0.7), dict(G=0.6, M=5.0, R_0=1.9, rho_0=2.2, k=0.3, T=7.0, m=1.5, rho=3.1)]
check(__file__, [('1', 't_ff', tff_MR), ('2', 't_ff', tff_rho), ('3', 't_ff', t3),
                 ('4', 'M_J', lambda v: float(MJ.subs({k: v['k'], T: v['T'], G: v['G'], m: v['m'], rho: v['rho']}))), ('5', '個数', n5), ('5', '指数', expo)], vals=vals, tol=1e-6)
