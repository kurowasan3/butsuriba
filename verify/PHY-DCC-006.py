# N31-1: bulb R = R0(1+beta P), R0=30, data 40V->0.50A
import sympy as sp, numpy as np
from scipy.optimize import brentq
R0=30; beta=sp.symbols('beta',positive=True)
b=sp.solve(sp.Eq(80,R0*(1+beta*40*0.5)),beta)[0]; print('beta=',sp.nsimplify(b))
b=sp.Rational(1,12)
I,V=sp.symbols('I V',positive=True)
# R=V/I, P=VI -> V/I = R0(1+beta V I)
Vsol=sp.solve(sp.Eq(V/I,R0*(1+b*V*I)),V)[0]; print('V(I)=',sp.simplify(Vsol))
Im=1/sp.sqrt(b*R0); print('Im=',Im,float(Im))
f=sp.lambdify(I,Vsol)
for i in [0.2,0.4,0.5,0.6]: print(i,f(i))
# bridge: left branch L (top) + R1=50 (bottom), right R2=R3=100; balance R_L=50
RL=50; P=sp.solve(sp.Eq(RL,R0*(1+b*sp.Symbol('P'))))[0]; IL=sp.sqrt(P/RL); print('balance: P=',P,'I=',IL,'E=',IL*(RL+50))
# E such that I_L=0.5 (G removed): E=V_L+50*0.5
E2=f(0.5)+50*0.5; print('E for 0.5A:',E2,' Va(from bottom)=',50*0.5,' Vb=',E2/2,' Vb-Va=',E2/2-25)
# with galvanometer (r_G=10 ohm) connected at E=65: solve nonlinear network numerically, check current direction b->a
def Vbulb(i): return R0*i/(1-b*R0*i*i)
Vbulbf=sp.lambdify(I,Vbulb(I))
def solve(E,rG=10.0):
    # unknowns: Va, Vb (bottom=0, top=E). bulb current from top to a: iL with E-Va=Vbulb(iL)
    def iL_of(Va):
        return brentq(lambda i: float(Vbulbf(i))-(E-Va),0,float(Im)-1e-12) if E-Va>0 else 0.0
    def F(Va):
        # given Va, solve Vb from right node KCL: (E-Vb)/100 = Vb/100 + (Vb-Va)/rG
        Vb=(E/100+Va/rG)/(2/100+1/rG)
        return iL_of(Va)+(Vb-Va)/rG - Va/50, Vb
    Va=brentq(lambda x: F(x)[0],1e-9,E-1e-9); Vb=F(Va)[1]
    return Va,Vb,(Vb-Va)/rG
for E in [40,65,200]: print('E=',E,'Va,Vb,iG(b->a)=',solve(E))
# second bulb replacing R1: midpoint = E/2 always

# 登録した答えとの照合（採点欄が無いので、答えの式・数値を表にして比べる）
_B,_R0,_I,_V=sp.symbols('B R_0 I V',positive=True)
_law=_V/_I-_R0*(1+_B*_V*_I)                                 # R_L=V/I、P=VI を特性の式に入れたもの
_b=sp.solve(_law.subs({_V:40,_I:sp.Rational(1,2),_R0:30}),_B)[0]
_VI=sp.solve(_law,_V)[0]; _IV=[w for w in sp.solve(_law,_I) if w.subs({_V:1,_R0:1,_B:1})>0]; assert len(_IV)==1
_IV=_IV[0]; _Imax=sp.limit(_IV,_V,sp.oo)                    # 電圧を大きくした極限の電流
assert sp.simplify(sp.diff(_IV,_V)).subs({_V:3,_R0:2,_B:.4})>0
_num={_B:_b,_R0:30}; _k=sp.lambdify(_V,_IV.subs(_num),'numpy'); _iL=lambda v: float(_k(v)) if v>1e-9 else v/30
assert np.all(np.diff(_k(np.geomspace(1e-2,1e4,2000)))>0)   # 電流は増え続け、上限は超えない
def _br(E,rG,low=lambda v:v/50):                            # a、b での電流の和を解く。rG=inf は G なし。戻り値：Va、Vb、G の電流（a→b）、L の電流
    vb=lambda va:(E/100+va/rG)/(1/50+1/rG)
    va=brentq(lambda x:_iL(E-x)-low(x)-(x-vb(x))/rG,0,E,xtol=1e-13,rtol=1e-14)
    return va,vb(va),(va-vb(va))/rG,_iL(E-va)
_inf=float('inf'); _E0=[brentq(lambda E:_br(E,g)[2],5,500) for g in (1.,10.,1e3)]       # (3) つり合う E は G の抵抗によらない
assert np.ptp(_E0)<1e-6
for _g in (1.,10.,1e3):                                     # つり合いは1か所だけ：下では a→b、上では b→a
    for _x in np.geomspace(.5,1e4,120): assert np.sign(_br(_x,_g)[2])==np.sign(_E0[0]-_x), _x
_E4=brentq(lambda E:_br(E,_inf)[3]-.5,1,500); _va,_vb=_br(_E4,_inf)[:2]                 # (4) G をはずした状態
assert _br(_E4,10.)[2]<0 and solve(65)[2]>0 and abs(solve(65)[2]+_br(65,10.)[2])<1e-7   # b→a（元の計算とも同じ）
assert all(abs(_br(x,10.,_iL)[2])<1e-9*x for x in np.geomspace(.5,1e4,60))              # (5) 同じ電球なら常に 0
_sets=[{_B:.13,_R0:1.7,_I:.9},{_B:.42,_R0:.83,_I:1.1}]
_tex=[('1 β',_b,sp.Rational(1,12),0),('1 β の近似値',_b,8.3e-2,2),('2 V',_VI,_R0*_I/(1-_B*_R0*_I**2),0),('2 Im',_Imax,1/sp.sqrt(_B*_R0),0),
      ('2 Im の値',_Imax.subs(_num),.63,2),('3 E',_E0[0],40,2),('4 E',_E4,65,2),('4 Va−Vb',_va-_vb,-7.5,2)]
for _n,_c,_f,_d in _tex:                                    # 名前、計算、答え、有効数字の桁（0 は式のまま比べる）
    for _s in _sets:
        _p,_a=[float(sp.sympify(w).subs(_s)) for w in (_c,_f)]
        assert abs((float(f'{_p:.{_d-1}e}') if _d else _p)-_a)<=1e-9*abs(_a), _n
print('PHY-DCC-006：答えの式・数値',len(_tex),'個と一致')
