# K20122-1 検証：抵抗につないだコンデンサーから誘電体を一定の速さで引き抜く
import sympy as sp
import numpy as np
from scipy.integrate import solve_ivp

C0, er, R, V0, tau, t, k, C = sp.symbols('C_0 epsilon_r R V_0 tau t k C', positive=True)

Ct = C0*(er - (er-1)*t/tau)
Ci = er*C0
kk = tau/((er-1)*R*C0)
Q = er*C0*V0*(Ct/Ci)**kk
# 回路方程式 dQ/dt = -Q/(R C)
print('ODE residual:', sp.simplify(sp.diff(Q, t) + Q/(R*Ct)))
Vt = sp.simplify(Q/Ct)
print('V(t) =', Vt)
Vend = sp.simplify(Vt.subs(t, tau))
print('V(tau) =', Vend)

# k=1/2 の場合のエネルギー
sub = {tau: (er-1)*R*C0/2}
V_half = sp.simplify(Vt.subs(sub))
print('k=1/2: V(t) =', V_half, '  V(tau) =', sp.simplify(Vend.subs(sub)))
J = sp.integrate((V_half**2/R), (t, 0, tau.subs(sub) if False else (er-1)*R*C0/2))
J = sp.simplify(J)
print('Joule heat =', J)
U0 = Ci*V0**2/2
U1 = sp.simplify(C0*Vend.subs(sub)**2/2)
print('U0 =', U0, ' U_end =', U1, ' W_agent = U_end - U0 + J =', sp.simplify(U1 - U0 + J))

# 一般の k: Joule = k Ci V0^2 /(2k-1) [1-(1/er)^(2k-1)]
Jgen = sp.integrate(V0**2*(C/Ci)**(2*k-2)*k, (C, C0, Ci))
print('general Joule =', sp.simplify(Jgen))

# 数値積分
C0n, ern, Rn, V0n = 1.0, 3.0, 1.0, 1.0
for kn in [0.5, 1.0, 2.0]:
    taun = kn*(ern-1)*Rn*C0n
    Cf = lambda tt: C0n*(ern - (ern-1)*tt/taun)
    sol = solve_ivp(lambda tt, y: [-y[0]/(Rn*Cf(tt)), (y[0]/Cf(tt))**2/Rn], [0, taun], [ern*C0n*V0n, 0],
                    rtol=1e-11, atol=1e-13, dense_output=True)
    Qe, Je = sol.y[0, -1], sol.y[1, -1]
    print(f'k={kn}: V_end sim {Qe/Cf(taun):.6f} formula {V0n*ern**(1-kn):.6f}   Joule sim {Je:.6f}', end='')
    if kn == 0.5:
        print(f' formula {ern*C0n*V0n**2/2*np.log(ern):.6f}')
    else:
        print(f' formula {kn*ern*C0n*V0n**2/(2*kn-1)*(1-(1/ern)**(2*kn-1)):.6f}')

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{C0:1.3,er:2.7,R:.8,V0:1.9,tau:3.1,t:1.2,k:.63,C:2.2}, {C0:.45,er:5.2,R:2.6,V0:.7,tau:.9,t:.31,k:1.8,C:.95}]
_s=sp.symbols('_s',positive=True)
_Ct=sp.integrate(C0/tau,(_s,0,t))+sp.integrate(er*C0/tau,(_s,t,tau))    # (1) 極板を幅で分けた並列：左の t/τ は真空，残りは誘電体
_dC=sp.simplify(sp.diff(_Ct,t)); _y=sp.Function('y')
_kk=sp.simplify(-1/(R*_dC))                                 # (2) dQ/dt=−Q/(RC)，dQ/dC=(dQ/dt)/(dC/dt)=kQ/C
_Q=sp.dsolve(sp.Eq(_y(C).diff(C),k*_y(C)/C),_y(C)).rhs
_Q=_Q.subs(sp.solve(sp.Eq(_Q.subs(C,er*C0),er*C0*V0),sp.Symbol('C1'),dict=True)[0]); _V=_Q/C
_tau=sp.solve(sp.Eq(_dC*V0+V0/R,0),tau)[0]                  # (3) V=V0 一定：dQ/dt=V0 dC/dt=−V0/R
_JW=lambda kk: [sp.simplify(sp.integrate(sp.powsimp(sp.simplify(_V.subs(k,kk)**2)),(C,C0,er*C0))*f) for f in (kk,sp.Rational(1,2))]
_J1,_W1=_JW(1); _J2,_W2=_JW(sp.Rational(1,2))               # 発熱 ∫V²/R dt=k∫V²dC，外力 ½V²|dC/dx| の仕事 ½∫V²dC
_Ve=_V.subs(C,C0)
check(__file__, [('1','C(t)',_Ct), ('2','Q',_Q), ('3','τ',_tau), ('4','V(τ)',_Ve.subs(k,sp.Rational(1,2))), ('5','V(τ)の極限値',_Ve.subs(k,0))], vals=_vals)
_tex=[('2 k',_kk,tau/((er-1)*R*C0)), ('3 V(t)',_V,V0*(C/(er*C0))**(k-1)), ('3 J',_J1,(er-1)*C0*V0**2), ('3 W',_W1,(er-1)*C0*V0**2/2),
      ('4 J',_J2,er*C0*V0**2*sp.log(er)/2), ('4 W',_W2,er*C0*V0**2*sp.log(er)/2), ('4 終わりのエネルギー',C0*_Ve.subs(k,sp.Rational(1,2))**2/2,er*C0*V0**2/2)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _v in _vals: assert _ok(sp.sympify(_f).subs(_v),sp.sympify(_c).subs(_v)), _n
# 数値積分：電荷・発熱・外力の仕事（力 ½V²|dC/dx|）を別々に積分し，収支と V(τ)>V0 の範囲を走査する
def _sim(c,e,r,v,T):
    cf=lambda s: c*(e-(e-1)*s/T)
    y=solve_ivp(lambda s,y:[-y[0]/(r*cf(s)),(y[0]/cf(s))**2/r,.5*(y[0]/cf(s))**2*(e-1)*c/T],[0,T],[e*c*v,0,0],rtol=1e-10,atol=1e-13).y[:,-1]
    return y[0]/c,y[1],y[2]
for _v in _vals:
    _c,_e,_r,_u=(float(_v[s]) for s in (C0,er,R,V0)); _t1=(_e-1)*_r*_c
    for _k in (.02,.3,.5,.9,.99,1.01,1.1,2,5):
        _a,_J,_W=_sim(_c,_e,_r,_u,_k*_t1)
        assert (_a>_u)==(_k<1) and _ok(_a,_Ve.subs({**_v,k:_k})) and _ok(_W,_J+_c*_a**2/2-_e*_c*_u**2/2,1e-6), _k
    for _k,_j,_w in ((1,_J1,_W1),(.5,_J2,_W2)):
        _a,_J,_W=_sim(_c,_e,_r,_u,_k*_t1); assert _ok(_J,_j.subs(_v)) and _ok(_W,_w.subs(_v))
    assert _ok(_sim(_c,_e,_r,_u,1e-5*_t1)[0],_e*_u,1e-4)     # 限りなく速い極限
