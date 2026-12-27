# O20173-2 sand grains lifted onto piston: hand work = ∫V dp ; isothermal vs adiabatic
import sympy as sp, numpy as np
from scipy.integrate import quad
p0,V0,p1,p=sp.symbols('p0 V0 p1 p',positive=True)
x=sp.symbols('x',positive=True) # p1/p0
# isothermal
Viso=p0*V0/p
Wiso=sp.integrate(Viso,(p,p0,p1)); print("W_hand iso=",sp.simplify(Wiso))
V1i=p0*V0/p1; Esand_i=(p1-p0)*V1i
print("E_sand iso=",sp.simplify(Esand_i))
Qout_i=sp.simplify(Wiso+p0*(V0-V1i)-Esand_i-0); print("Q_out iso =",Qout_i)
# adiabatic gamma=5/3
Vad=V0*(p0/p)**sp.Rational(3,5)
Wad=sp.simplify(sp.integrate(Vad,(p,p0,p1))); V1a=Vad.subs(p,p1)
print("W_hand ad=",Wad," vs 5/2(p1V1-p0V0)=",sp.simplify(Wad-sp.Rational(5,2)*(p1*V1a-p0*V0)))
dU=sp.Rational(3,2)*(p1*V1a-p0*V0); Esand_a=(p1-p0)*V1a; Watm=p0*(V0-V1a)
print("energy balance ad: W_hand + W_atm - E_sand - dU =",sp.simplify(Wad+Watm-Esand_a-dU))
Won=-sp.integrate(p0*V0**sp.Rational(5,3)*sp.Symbol('V')**sp.Rational(-5,3),(sp.Symbol('V'),V0,V1a))
print("W_hand/W_on_gas =",sp.simplify(Wad/Won))
# then cool at p1 to V1i; total heat released
Qcool=sp.Rational(5,2)*p1*(V1a-V1i)
# overall energy for route2: W_hand_ad + W_atm(total, V0->V1i) - E_sand(final) = Qout_total (dU=0)
Qout_2=sp.simplify(Wad+p0*(V0-V1i)-Esand_i)
print("Qout route2 via balance =",Qout_2, " check vs (work on gas during ad? ) -> Qcool=",sp.simplify(Qcool))
print("difference Qout2-Qout_iso =",sp.simplify(Qout_2-Qout_i - (Wad-Wiso)))
# check Qout2 == Qcool  (adiabatic part no heat)
print("Qout2 - Qcool =",sp.simplify(Qout_2-Qcool))
# hmm need: sand stays on piston during cooling, piston descends -> sand loses PE, atmosphere works
# numbers x=2
for name,expr in [("Wiso",Wiso),("Wad",Wad),("Esand_i",Esand_i),("Qcool",Qcool)]:
    print(name, sp.N(sp.expand_log(sp.simplify(expr.subs(p1,2*p0)/(p0*V0)),force=True)))
print("2^(2/5)=",2**0.4)
# numeric: discrete grains simulation, adiabatic
N=200000; pp=1.0; VV=1.0; Wh=0.0; dp=1.0/N
for i in range(N):
    Wh+=VV*dp   # lift grain of mass S dp/g to height V/S
    pp+=dp; VV=(1.0/pp)**0.6
print("discrete adiabatic hand work",Wh)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
def _cmp(tab):                           # 名前、計算、答え、値の組
    for nm,c,w,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_)), nm
_S,_g,_ms,_D=sp.symbols('S g m_s Delta',positive=True)   # 採点器は Δp を Δ×p と読む
_mass=sp.solve(sp.Eq(p*_S,p0*_S+_ms*_g),_ms)[0]          # つり合いから、圧力 p のときの砂の質量
_dm=sp.diff(_mass,p)*_D*p
_vs=[{p0:1.3,V0:.7,p1:3.1,p:1.9,_S:.37,_g:9.8,_D:.013},{p0:.9,V0:2.3,p1:1.7,p:1.2,_S:.082,_g:9.8,_D:.021}]
_Vs=sp.Symbol('V',positive=True)
_onA=-sp.integrate(p0*(V0/_Vs)**sp.Rational(5,3),(_Vs,V0,V1a))                  # 気体がされた仕事 -∫p dV
_onI=-sp.integrate(p0*V0/_Vs,(_Vs,V0,V1i))
_Eh=lambda V: sp.diff(_mass,p)*(p1-p0)*_g*V/_S                                  # 砂の位置エネルギー Mg×高さ
_r2=lambda e: float(f'{float(e.subs({p1:2*p0}).subs({p0:1,V0:1})):.2g}')           # 有効数字2桁
check(__file__, [('1','砂の質量',_dm), ('2','W_h',Wiso), ('2','E',_Eh(V1i)), ("4","W_h'",Wad), ('4','倍率',Wad/_onA),
                 ('5','W_h/(p_0V_0)',_r2(Wiso)), ('5',"W_h'/(p_0V_0)",_r2(Wad))], vals=_vs)
_cool=sp.Rational(3,2)*p1*(V1a-V1i)+p1*(V1a-V1i)                               # 定圧で冷やす間の放熱＝内部エネルギーの減少＋された仕事
_cmp([('1 ΔW',_dm*_g*_Vs/_S,_Vs*_D*p,[{**_s,_Vs:.61} for _s in _vs]),
      ('3 Q（第一法則）',_onI,p0*V0*sp.log(p1/p0),_vs), ('3 Q（全体の収支）',Wiso+p0*(V0-V1i)-_Eh(V1i),p0*V0*sp.log(p1/p0),_vs),
      ('3 大気の仕事',p0*(V0-V1i),p0*(V0-p0*V0/p1),_vs), ('3 打ち消し',p0*(V0-V1i),_Eh(V1i),_vs),
      ("4 Q'",_cool,sp.Rational(5,2)*((p1/p0)**sp.Rational(2,5)-1)*p0*V0,_vs)])
assert _ok(Wh,Wad.subs({p0:1,V0:1,p1:2}),1e-4) and _r2(Wad)>_r2(Wiso)          # 砂粒を1つずつのせる数値計算
assert _ok(quad(lambda q:1/q,1,2)[0],Wiso.subs({p0:1,V0:1,p1:2}))
assert _ok(sp.Rational(5,2)*(sp.Float('1.32')-1),_r2(Wad)) and all(V1a.subs(_s)>V1i.subs(_s) for _s in _vs)
