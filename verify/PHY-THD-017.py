# 改題（2026-12-30）：U 字管に閉じ込めた単原子分子気体の加熱。液面の差 2x による P(V)、熱量、仕事の分配、モル比熱
import sympy as sp, numpy as np
from scipy.integrate import quad
rho,g,S,l,T0,R,V,p0=sp.symbols('rho g S l T_0 R V p_0',positive=True)
x=sp.symbols('x',positive=True)
# 液面の位置から直接：左の液面が x 下がる → 気体の圧力 = 大気圧 + ρ g (2x)
P_x=p0+2*rho*g*x; V_x=S*(l+x)
n=sp.simplify((p0*S*l/(R*T0)).subs(p0,4*rho*g*l))
P_V=sp.simplify(P_x.subs(x,V/S-l).subs(p0,4*rho*g*l))
T_V=sp.simplify(P_V*V/(n*R))
# 仕事を x で数値積分、液体の位置エネルギーを液柱の重心から
num={rho:1000.,g:9.8,S:2e-4,l:0.19,T0:290.,R:8.31}
P_num=sp.lambdify(x,(P_x.subs(p0,4*rho*g*l)).subs(num))
W_num=quad(lambda xx:P_num(xx)*num[S],0,num[l])[0]
assert abs(W_num-5*num[rho]*num[g]*num[S]*num[l]**2)<1e-9*W_num
PE=num[rho]*num[S]*num[l]*num[g]*num[l]; Watm=4*num[rho]*num[g]*num[l]*num[S]*num[l]
assert abs(W_num-PE-Watm)<1e-9*W_num
T2=sp.simplify(T_V.subs(V,2*S*l))
Q=sp.simplify(sp.Rational(3,2)*n*R*(T2-T0)+5*rho*g*S*l**2)
# モル比熱：ΔQ/(n ΔT) を数値微分で
def C_num(Vv,p0v,vals):
    Pf=lambda VV:p0v+2*vals[rho]*vals[g]*(VV/vals[S]-vals[l]); nn=p0v*vals[S]*vals[l]/(vals[R]*vals[T0])
    h=1e-7*Vv; dT=(Pf(Vv+h)*(Vv+h)-Pf(Vv)*Vv)/(nn*vals[R]); dQ=1.5*nn*vals[R]*dT+quad(Pf,Vv,Vv+h)[0]
    return dQ/(nn*dT)
C_V=sp.Rational(3,2)*R+R*(S*l+V)/(S*l+2*V)
for Vv in (num[S]*num[l],1.5*num[S]*num[l],2*num[S]*num[l]):
    assert abs(C_num(Vv,4*num[rho]*num[g]*num[l],num)-float(C_V.subs(num).subs(V,Vv)))<1e-5
C0=sp.Rational(3,2)*R+R*p0/(p0+2*rho*g*l)
for p0v in (1e3,1e5,1e9):
    assert abs(C_num(num[S]*num[l],p0v,num)-float(C0.subs(num).subs(p0,p0v)))<1e-5
assert abs(float(C0.subs(num).subs(p0,1e15))-2.5*num[R])<1e-6
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{rho:1.3,g:9.8,S:0.7,l:0.45,T0:1.9,R:8.31,V:0.5,p0:2.3},{rho:0.6,g:2.0,S:1.7,l:1.2,T0:3.3,R:1.1,V:2.9,p0:0.4}]
check(__file__,[('1','P_1',4*rho*g*l),('1','n',n),('2','P',P_V),('2','T',T_V),('3','T_2',T2),('3','Q',Q),('4','W',5*rho*g*S*l**2),
  ('5','C',C_V),('5','C(Sℓ)',C_V.subs(V,S*l)),('5','C(2Sℓ)',C_V.subs(V,2*S*l)),('6','C_0',C0),('6','極限',sp.limit(C0,p0,sp.oo))],vals=vals)
