# K20253-1: gas with U = alpha P V and u=u(T) -> P ∝ T^(alpha+1)
import sympy as sp, numpy as np
from scipy.integrate import quad
a,P,V,T,c,dT,V1,V2=sp.symbols('alpha P V T c dT V1 V2',positive=True)
# (2) adiabat: dU = -P dV with U = a P V
Pf=sp.Function('P')
sol=sp.dsolve(sp.Eq(a*(Pf(V)+V*Pf(V).diff(V)),-Pf(V)),Pf(V)); print('(2) adiabat:',sol,' -> gamma=(a+1)/a')
# (1) isothermal: P const, Q = dU + P dV = a P dV + P dV
print('(1) Q=(a+1)P(V2-V1)')
# (3) thin cycle: efficiency dP(V2-V1)/((a+1)P(V2-V1)) = dT/T  -> dP/dT=(a+1)P/T
Pt=sp.Function('P'); s=sp.dsolve(sp.Eq(Pt(T).diff(T),(a+1)*Pt(T)/T),Pt(T)); print('(3)',s)
# numerical check: finite Carnot cycle with P=c T^(a+1) has efficiency exactly 1-TL/TH; other exponent fails
def carnot_eff(alpha,x,TH=2.0,TL=1.0,VA=1.0,VB=3.0):
    Pof=lambda T: T**x
    g=(alpha+1)/alpha
    PH,PL=Pof(TH),Pof(TL)
    # isothermal at TH from VA to VB ; adiabat from VB to P=PL ; isothermal back ; adiabat to VA
    VC=VB*(PH/PL)**(1/g); VD=VA*(PH/PL)**(1/g)
    QH=(alpha+1)*PH*(VB-VA); QL=(alpha+1)*PL*(VC-VD)
    Wad1=quad(lambda v: PH*(VB/v)**g,VB,VC)[0]; Wad2=quad(lambda v: PL*(VD/v)**g,VD,VA)[0]
    W=PH*(VB-VA)+Wad1-PL*(VC-VD)+Wad2
    return W/QH, QH/TH-QL/TL
for al in (1,2,3,1.5):
    print(f' alpha={al}: x=alpha+1 -> eff={carnot_eff(al,al+1)[0]:.6f} (Carnot 0.5), Clausius sum={carnot_eff(al,al+1)[1]:.2e};  x=alpha -> eff={carnot_eff(al,al)[0]:.6f}')
# (4) free expansion: U const -> u halves -> T'=T*2^(-1/(a+1)); slow adiabatic: T V^(1/a) const
x=a+1
Tad=sp.simplify((2)**(-1/a)); Tfree=2**(-1/(a+1))
print('(4) free:',Tfree,' adiabatic:',Tad)
# check adiabatic T V^(1/a): P V^((a+1)/a) const and P ∝ T^(a+1)
print('   T^(a+1) V^((a+1)/a) = (T V^(1/a))^(a+1)  ok')
for al in (1,2,3): print('   alpha',al,'free',2**(-1/(al+1)),'adiab',2**(-1/al))
# (5) spring: P = beta V, heat from T0 to 2T0: Q = a Δ(PV) + ∫P dV = (a+1/2)(P2V2-P1V1); P2V2=4^(a+1) P1V1
b,Vv=sp.symbols('beta Vv',positive=True)
V1s=sp.symbols('V_1',positive=True); k=2**(a+1)
Q=a*(b*(k*V1s)**2-b*V1s**2)+sp.integrate(b*Vv,(Vv,V1s,k*V1s))
print('(5) Q/(P1V1)=',sp.simplify(Q/(b*V1s**2)),' expected (a+1/2)(4^(a+1)-1):',sp.simplify(Q/(b*V1s**2)-(a+sp.Rational(1,2))*(4**(a+1)-1))==0)
# check T doubling consistent: P=βV and P=cT^(a+1): V∝T^(a+1) -> V2/V1 = 2^(a+1)
print('   alpha=3:',float(((3+0.5)*(4**4-1))))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
_D,_P1,_d=sp.symbols('Delta P_1 delta',positive=True)              # 採点器は ΔP を Δ×P と読む
_Q=a*P*(V2-V1)+sp.integrate(P,(V,V1,V2))                           # 温度一定なら u=αP も一定：吸収熱＝ΔU＋P(V2-V1)
_g=sp.simplify(-V*sp.solve(sp.Eq(a*(Pf(V)+V*Pf(V).diff(V)),-Pf(V)),Pf(V).diff(V))[0]/Pf(V))    # 断熱：-dlogP/dlogV
_PH=P+_d; _VC,_VD=[_x*(_PH/P)**(1/_g) for _x in (V2,V1)]           # 断熱膨張の後の体積
_Wn=_PH*(V2-V1)+a*(_PH*V2-P*_VC)-P*(_VC-_VD)-a*(_PH*V1-P*_VD)      # 1周の仕事（断熱の部分は U の減少）
_W1=sp.simplify(sp.diff(_Wn,_d).subs(_d,0))                        # ΔP の1次の係数
_x=sp.simplify(T*(_Q/(_W1*T))/P)                                   # W/Q=ΔT/T → x=(T/P)(ΔP/ΔT)
_xn=lambda al: brentq(lambda q: carnot_eff(al,q)[0]-.5,.3,al+4)     # 有限のサイクルの効率が 1-TL/TH になる指数
_fr=lambda s: brentq(lambda t: t**_xn(s[a])-.5,.01,1)               # 自由膨張：U 一定で体積2倍 → u（∝T^x）が半分
_sl=lambda s: brentq(lambda t: t**_xn(s[a])-2**-float(_g.subs(a,s[a])),.01,1)      # 断熱：P が 2^{-γ} 倍
def _Qs(s):                                                      # P=βV，P∝T^x → 温度2倍で体積 2^x 倍
    k=2**_xn(s[a]); return s[a]*s[_P1]*s[V1]*(k*k-1)+quad(lambda u: s[_P1]*u/s[V1],s[V1],k*s[V1])[0]
_v=[{a:1.7,P:2.3,V1:.8,V2:1.9,_D:.01,_P1:1.4},{a:2.6,P:.7,V1:1.3,V2:4.1,_D:.02,_P1:3.1}]
check(__file__, [('1','Q',_Q), ('2','γ',_g), ('3','正味の仕事',_W1*_D*P), ('3','x',_x), ('4',"T'/T",_fr), ('4',"T''/T",_sl), ('5','吸収した熱',_Qs)], vals=_v)
for _s in _v:
    assert abs(_xn(_s[a])/float(_x.subs(_s))-1)<1e-6                 # 微小サイクルの x と有限サイクルの x
    assert _sl(_s)<_fr(_s)<1                                        # T''<T'<T
    # (3) の記述：ΔP/P=(α+1)ΔT/T。有限の小さい差で、効率が ΔT/(T+ΔT) になる ΔP/P から確かめる
    _e=1e-5; _r=brentq(lambda q: float(_Wn.subs({**_s,_d:q*_s[P]}))/float(_Q.subs({**_s,P:_s[P]*(1+q)}))-_e/(1+_e),1e-6,1e-3,xtol=1e-14)
    assert abs(_r/_e/(_s[a]+1)-1)<1e-3
