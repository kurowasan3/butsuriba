# PHY-THD-048 排除体積をもつ気体の断熱変化
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
n,R,b,V,T,C,a,V1,V2,T1=sp.symbols('n R b V T C a V1 V2 T1',positive=True)
# dT/dV from dE=-p dV
dTdV=-(sp.Rational(2,3))*T/(V-n*b)
Tf=sp.Function('T')
sol=sp.dsolve(sp.Eq(Tf(V).diff(V),-(sp.Rational(2,3))*Tf(V)/(V-n*b)),Tf(V)); print(sol)
# power ansatz
Ta=C*(V-n*b)**a
print('a=',sp.solve(sp.simplify(sp.diff(Ta,V)-dTdV.subs(T,Ta)),a))
T2=T1*((V1-n*b)/(V2-n*b))**sp.Rational(2,3)
W=sp.Rational(3,2)*n*R*(T2-T1); print('W_on =',sp.simplify(W))
# numeric: integrate W=-∫p dV along adiabat
nn,RR,bb,v1,v2,t1=1.0,8.314,3e-5,1e-3,1e-4,300.0
f=lambda Vv,y:[-(2/3)*y[0]/(Vv-nn*bb), -nn*RR*y[0]/(Vv-nn*bb)]
s=solve_ivp(f,[v1,v2],[t1,0],rtol=1e-11,atol=1e-12)
T2n=t1*((v1-nn*bb)/(v2-nn*bb))**(2/3)
print('T2 num',s.y[0,-1],'formula',T2n,' work on gas num',-s.y[1,-1]*(-1), 'formula',1.5*nn*RR*(T2n-t1))
print('ideal T2',t1*(v1/v2)**(2/3))
# Cp check: at const p, p(V-nb)=nRT -> p dV = nR dT  => Cp=Cv+R
# (5) numbers: V1-nb = 8 (V2-nb) -> T2=4T1
print('ratio 8 ->',8**(2/3))
print('check a=-2/3:',sp.simplify(sp.diff(Ta,V)-dTdV.subs(T,Ta)).subs(a,-sp.Rational(2,3)))
# (5) after free expansion back to V1 at T=4T1, adiabatic expansion to T1: (V3-nb)=(V1-nb)*4**(3/2)
print('V3-nb =',4**1.5,'*(V1-nb)')

# 登録した答えとの照合
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
def _cmp(tab):                           # 名前、計算、答え、値の組
    for nm,c,w,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_)), nm
_vs=[{n:1.3,R:8.31,b:.031,V:1.7,T:311.,V1:2.9,V2:.67,T1:293.},{n:.7,R:8.31,b:.052,V:.61,T:402.,V1:1.8,V2:.23,T1:337.}]
_p=n*R*T/(V-n*b); _q=sp.Symbol('q')
_dT=sp.solve(sp.Rational(3,2)*n*R*_q+_p,_q)[0]                            # (3/2)nRΔT=-pΔV
_as=sp.Symbol('a_'); _a=sp.solve(sp.simplify((V-n*b)*(_as/(V-n*b)-_dT/T)),_as)[0]    # (ΔT/T)=aΔV/(V-nb)
def _adi(s,va,vb,ta,bb):                                                  # 断熱変化の数値積分：終わりの温度と、気体がされた仕事
    z=solve_ivp(lambda v,y:[-s[n]*s[R]*y[0]/(v-s[n]*bb)/(1.5*s[n]*s[R]),-s[n]*s[R]*y[0]/(v-s[n]*bb)],[va,vb],[ta,0],rtol=1e-11,atol=1e-9)
    return z.y[0,-1],z.y[1,-1]
from scipy.optimize import brentq
_tab=[('1',_dT,-2*T/(3*(V-n*b)),_vs), ('2',_a,-sp.Rational(2,3),[{}])]
for _s in _vs:
    _t2,_w=_adi(_s,_s[V1],_s[V2],_s[T1],_s[b]); _ti,_=_adi(_s,_s[V1],_s[V2],_s[T1],0)
    _tab.append(('3 W',_w,sp.Rational(3,2)*n*R*T1*(((V1-n*b)/(V2-n*b))**sp.Rational(2,3)-1),[_s])); assert _t2>_ti     # b=0 より高い
    _nb=_s[n]*_s[b]; _v2=_nb+(_s[V1]-_nb)/8; _t2,_w12=_adi(_s,_s[V1],_v2,_s[T1],_s[b])
    _t3=_t2                                                              # 真空への膨張：仕事も熱も0なので (3/2)nRT が不変
    _v4=brentq(lambda v:_adi(_s,_s[V1],v,_t3,_s[b])[0]-_s[T1],_s[V1]*1.5,_s[V1]*20,xtol=1e-12); _w34=_adi(_s,_s[V1],_v4,_t3,_s[b])[1]
    _tab+=[('4 T_2',_t2,4*T1,[_s]), ('5 T_3',_t3,4*T1,[_s]), ('6 V_4-nb',_v4-_nb,8*(V1-n*b),[_s]), ('6 仕事の総和/W',(_w12+_w34)/_w12,0,[_s])]
    assert _w12>0>_w34
_ok=lambda x,y,t=1e-6: abs(float(x)-float(y))<=t*max(abs(float(y)),.1)
_cmp(_tab)
assert _ok(s.y[0,-1],T2n) and _ok(s.y[1,-1],1.5*nn*RR*(T2n-t1))            # はじめの数値積分
print('PHY-THD-048：答えの式',len(_tab),'個と一致')
