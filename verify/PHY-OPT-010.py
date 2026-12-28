# N09-1: fringe count measures density, not temperature
import sympy as sp
T0,T,w,lam,d0,g=sp.symbols('T0 T w lambda delta0 gamma',positive=True)
# n-1 = K*rho ; constant pressure: rho ∝ 1/T
N=(d0 - d0*T0/T)*w/lam; print("N(T)=",sp.simplify(N), " limit:",sp.limit(N,T,sp.oo))
vals={d0:2.53e-4,w:0.100,lam:633e-9,T0:300}
C=(d0*w/lam).subs(vals); print("delta0*w/lam =",C)
Tsol=sp.solve(sp.Eq(N.subs(vals),10),T); print("T =",Tsol)
R=8.31; nu=41.6/(2.5*R*(Tsol[0]-300)); print("nu =",nu)
# alternative: first law: Q = dU + p dV = 3/2 nu R dT + nu R dT
print("Q check",(1.5+1)*0.0200*R*(Tsol[0]-300))
# adiabatic halving: rho doubles -> N = d0*w/lam*(2-1)
print("adiabatic N =",C, " T =",300*2**(sp.Rational(2,3)), float(300*2**(sp.Rational(2,3))))

# 登録した答えとの照合
import numpy as np
from scipy.integrate import solve_ivp
_pr,_nu=sp.symbols('p nu',positive=True)                       # はじめの圧力を 1 とする圧力の比、物質量
_ex=lambda p_,T_: d0*p_*T0/T_                                  # n-1 は密度に比例、密度は p/T に比例
_Nf=lambda p_,T_: (_ex(p_,T_)-_ex(1,T0))*w/lam                 # 光路長の変化÷波長（増える向きを正）
_N1=_Nf(2,2*T0)                                                # 体積一定：T が2倍なら p も2倍
_N2=-_Nf(1,T); _lim=sp.limit(_N2,T,sp.oo)
_nm={d0:sp.Rational(253,10**6),w:sp.Rational(1,10),lam:sp.Rational(633,10**9),T0:300}
_T3=sp.solve(sp.Eq(_N2.subs(_nm),10),T); assert len(_T3)==1; _T3=_T3[0]
_nu3=sp.solve(sp.Eq(sp.Rational(3,2)*_nu*8.31*(_T3-300)+_nu*8.31*(_T3-300),41.6),_nu)[0]       # Q=ΔU+pΔV
_ad=solve_ivp(lambda V_,T_: [-T_[0]/V_/1.5],[1,.5],[300.],rtol=1e-11,atol=1e-11).y[0,-1]       # (3/2)νR dT=-(νRT/V) dV
_N4=float(_Nf(2*_ad/300,_ad).subs(_nm))                        # pV/T 一定
_r3=lambda z: float(f'{float(z):.3g}')
_vs=[{d0:3.1e-4,w:.137,lam:5.9e-7,T0:287.,T:431.},{d0:1.9e-4,w:.083,lam:4.7e-7,T0:311.,T:903.}]
_tab=[('1 本数',_N1,0,_vs), ('2 N',_N2,d0*w/lam*(1-T0/T),_vs), ('2 上限',_lim,d0*w/lam,_vs),
      ('3 T',_r3(_T3),400,[{}]), ('3 物質量',_r3(_nu3),2.00e-2,[{}]), ('4 本数',round(_N4),40,[{}]), ('4 温度',_r3(_ad),476,[{}])]
for _n,_c,_q,_vv in _tab:                                      # 名前、計算、答え、値の組
    for _s in _vv:
        _a,_b=float(sp.sympify(_c).subs(_s)),float(sp.sympify(_q).subs(_s)); assert abs(_a-_b)<=1e-9*abs(_b)+1e-12, _n
assert abs(_ad-300*1.587)<=300*.0005 and all(sp.diff(_N2,T).subs(_s)>0 for _s in _vs)       # N は T とともに増え、上限を超えない
print('T, 物質量, 断熱の本数, 温度 =',float(_T3),float(_nu3),_N4,_ad)
print('PHY-OPT-010：答えの式',len(_tab),'個と一致')
