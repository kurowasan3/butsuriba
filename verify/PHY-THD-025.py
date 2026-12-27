# K20073-1: 張力が温度と伸びに比例するゴムひもの熱力学
import sympy as sp
A,C,T,T1,T2,x,M,g,xa,xb=sp.symbols('A C T T1 T2 x M g x_a x_b',positive=True)
X=A*T*x   # tension; U=C T ; dU = dQ + X dx
# (1) constant load Mg: x=Mg/(A T); heating T1->T2
x1=M*g/(A*T1); x2=M*g/(A*T2)
Q=C*(T2-T1)-sp.integrate(M*g,(x,x1,x2))   # dQ = C dT - X dx, X=Mg const
print('(1) rise =',sp.simplify(x1-x2),' Q =',sp.simplify(Q))
# (2) adiabatic: C dT = A T x dx -> T = T1 exp(A(x^2-x1^2)/(2C))
Tf=sp.Function('Tf')
sol=sp.dsolve(sp.Eq(C*Tf(x).diff(x),A*Tf(x)*x),Tf(x),ics={Tf(xa):T1})
print('(2) adiabat:',sp.simplify(sol.rhs))
# (3) Carnot: at T2 contract xa->xb (xb<xa) absorbing heat; adiabatic contraction xb->xc to T1; at T1 stretch xc->xd; adiabatic stretch xd->xa to T2
xc=sp.sqrt(xb**2-2*C/A*sp.log(T2/T1)); xd=sp.sqrt(xa**2-2*C/A*sp.log(T2/T1))
# check adiabats
chk=lambda xi,xf,Ti: sp.simplify(Ti*sp.exp(A*(xf**2-xi**2)/(2*C)))
print('adiabat B->C gives',chk(xb,xc,T2),' D->A gives',chk(xd,xa,T1))
Qin=sp.integrate(-A*T2*x,(x,xa,xb))   # dQ = -X dx at const T
Qout=-sp.integrate(-A*T1*x,(x,xc,xd))
print('Qin=',sp.simplify(Qin),' Qout=',sp.simplify(Qout),' eff=',sp.simplify(1-Qout/Qin))
W=sp.simplify(Qin-Qout)
# net work by band over cycle = -∮X dx ; compute directly
Wd=-(sp.integrate(A*T2*x,(x,xa,xb))+sp.integrate(A*T1*x,(x,xc,xd)))
# adiabatic segments: work = -dU
Wd+= -(C*(T1-T2)) - (C*(T2-T1))
print('W check:',sp.simplify(W-Wd))
# (4) isometric-isothermal cycle efficiency
D=A*(xa**2-xb**2)/2
eta2=(T2-T1)*D/(C*(T2-T1)+T2*D)
print('(4) eta=',sp.simplify(eta2),'  Carnot - eta =',sp.factor(sp.simplify((T2-T1)/T2-eta2)))
# numeric check of (4) by direct integration of dQ along each leg
import numpy as np
vals={A:2.0,C:3.0,T1:300.,T2:400.,xa:1.5,xb:0.8}
Wn=(vals[T2]-vals[T1])*vals[A]*(vals[xa]**2-vals[xb]**2)/2
Qinn=vals[C]*(vals[T2]-vals[T1])+vals[A]*vals[T2]*(vals[xa]**2-vals[xb]**2)/2
print('numeric eta',Wn/Qinn,' formula',float(eta2.subs(vals)),' carnot',1-300/400)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_T0,_x0=sp.symbols('T_0 x_0',positive=True)
_ad=sol.rhs.subs({T1:_T0,xa:_x0})                          # 断熱変化の微分方程式の解：(x0,T0) から x まで
def _xx(Ti,xi,Te):                 # 断熱で (xi,Ti) から温度 Te になる伸び（正の解）
    u=sp.Symbol('u',real=True); return sp.sqrt(sp.solve(sp.Eq(_ad.subs({_x0:xi,_T0:Ti}).subs(x,sp.sqrt(u)),Te),u)[0])
_v=[{A:2.1,C:3.3,T1:300.,T2:410.,xa:1.9,xb:1.2,M:47.,g:9.8,_T0:290.,_x0:.4,x:1.3},{A:.9,C:1.4,T1:250.,T2:370.,xa:2.7,xb:1.6,M:31.,g:9.8,_T0:330.,_x0:.7,x:1.8}]
_xc,_xd=_xx(T2,xb,T1),_xx(T2,xa,T1)
_Wc=-(sp.integrate(A*T2*x,(x,xa,xb))+sp.integrate(A*T1*x,(x,xb,xa)))              # 伸び一定の部分は仕事0
_Qc=C*(T2-T1)+Qin                                          # 伸び一定の加熱＋T2 での等温で吸収
_e,_e2=1-(-sp.integrate(-A*T1*x,(x,_xc,_xd)))/Qin,_Wc/_Qc
check(__file__, [('1','h',x1-x2), ('2','T',_ad), ('3','Q_in',Qin), ('3','η',_e), ('4',"η'",_e2)], vals=_v)
_lg,_d=2*C/A*sp.log(T2/T1),xa**2-xb**2
_tex=[('1 Q1',Q,C*(T2-T1)+(M*g)**2*(T2-T1)/(A*T1*T2),_v), ('3 xc',_xc,sp.sqrt(xb**2-_lg),_v), ('3 xd',_xd,sp.sqrt(xa**2-_lg),_v),
      ('3 Qout',sp.integrate(A*T1*x,(x,_xc,_xd)),A*T1*_d/2,_v), ('4 差',_e-_e2,2*C*(T2-T1)**2/(T2*(2*C*(T2-T1)+A*T2*_d)),_v)]
for _n,_c,_f,_vs in _tex:                # 名前、計算、答え、値の組
    for _s in _vs: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _s in _v: assert float((x1-x2).subs(_s))>0 and float((_e-_e2).subs(_s))>0      # おもりは上がる、η'<η
# (3) x_b の条件：T2 から断熱で縮めて（伸びが正のうちに）T1 まで下がるかを走査した結果と比べる
_rg=np.random.default_rng(0); _cnt=[0,0]; _fT=sp.lambdify((x,_x0,_T0,A,C),_ad)
for _ in range(400):
    _a,_c,_t1,_t2,_b=_rg.uniform(.5,3),_rg.uniform(.5,3),_rg.uniform(200,300),_rg.uniform(310,500),_rg.uniform(.05,2.5)
    _has=bool(np.min(_fT(np.linspace(1e-6,_b,2001),_b,_t2,_a,_c))<_t1)
    assert _has==(_b**2>2*_c/_a*np.log(_t2/_t1)), '3 条件'
    _cnt[_has]+=1
assert min(_cnt)>50
print('PHY-THD-025：記述欄の式',len(_tex),'個と一致')
