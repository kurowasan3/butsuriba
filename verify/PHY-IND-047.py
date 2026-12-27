# S0528-1: rod on rails in loop encircling solenoid; flux Phi_s changes 0->Phi1
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
# equations: R I = -dPhis/dt - B l u ; m du/dt = B l I  (I counterclockwise from above, x to the right)
m,R,B,l,P1,T,t=sp.symbols('m R B l Phi1 T t',positive=True)
tm=m*R/(B*l)**2; a=P1/T
u=sp.Function('u')
us=sp.dsolve(sp.Eq(m*u(t).diff(t),B*l*(-a-B*l*u(t))/R),u(t),ics={u(0):0}).rhs
uexp=-(a/(B*l))*(1-sp.exp(-t/tm))
print('(5) u(t)',sp.simplify(us-uexp))
uT=uexp.subs(t,T)
x_ramp=sp.integrate(uexp,(t,0,T)); x_after=uT*tm
print('(5) total displacement',sp.simplify(x_ramp+x_after))  # expect -Phi1/(B l)
I_ramp=sp.simplify(m*uexp.diff(t)/(B*l)); print('I during ramp',I_ramp)
# fast limit: impulse
v1=B*l*P1/(m*R); print('(fast) disp',sp.simplify(v1*tm), ' KE',sp.simplify(m*v1**2/2))
# generic profiles numeric
def run(prof, dprof, mv=0.2,Rv=0.5,Bv=0.8,lv=0.3,P1v=0.06):
    def f(tt,y):
        x,uu,q=y
        I=(-dprof(tt)-Bv*lv*uu)/Rv
        return [uu,Bv*lv*I/mv,I]
    s=solve_ivp(f,[0,60],[0,0,0],rtol=1e-10,atol=1e-13,max_step=0.005)
    return s.y[0,-1],s.y[1,-1],s.y[2,-1],-P1v/(Bv*lv)
P1v=0.06
for name,dp in [('exp tau=0.3',lambda tt:P1v/0.3*np.exp(-tt/0.3)),
                ('sin^2 pulse 2s',lambda tt:(P1v/2*(1-np.cos(np.pi*tt/2))*0+ (P1v*np.pi/4*np.sin(np.pi*tt/2) if tt<2 else 0))),
                ('linear 1s',lambda tt:P1v/1.0 if tt<1 else 0.0)]:
    print(name,'x_final,u_final,Q =',run(None,dp),' expect x=-Phi1/(Bl)')
# sign of current change exactly at T for linear ramp (numeric)
mv,Rv,Bv,lv,Tv=0.2,0.5,0.8,0.3,1.0
def f(tt,y):
    dP=P1v/Tv if tt<Tv else 0.0
    I=(-dP-Bv*lv*y[1])/Rv; return [y[1],Bv*lv*I/mv]
s=solve_ivp(f,[0,5],[0,0],rtol=1e-10,atol=1e-13,max_step=0.001,dense_output=True)
for tt in [0.5,0.999,1.001,2]:
    y=s.sol(tt); dP=P1v/Tv if tt<Tv else 0.0
    print('t',tt,'I',(-dP-Bv*lv*y[1])/Rv)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
from scipy.optimize import bisect
_vals=[{m:.7,R:1.3,B:.9,l:1.6,P1:2.1,T:.83,t:.31}, {m:1.9,R:.6,B:1.7,l:.45,P1:.7,T:2.6,t:1.7}]
_uT=us.subs(t,T); _ua=_uT*sp.exp(-t/tm)                       # t>T：m du/dt = -B^2 l^2 u/R で減る（t は T からの時間）
_Ir=(-P1/T-B*l*us)/R; _Ia=-B*l*_ua/R                         # 回路の式 R I = -dΦs/dt - B l u
_Q=sp.simplify(sp.integrate(_Ir,(t,0,T))+sp.integrate(_Ia,(t,0,sp.oo)))
_x=sp.simplify(sp.integrate(us,(t,0,T))+sp.integrate(_ua,(t,0,sp.oo)))
def _rev(s):                                                  # 電流の符号が変わる時刻を数値でさがす
    _s={_c:_v for _c,_v in s.items() if _c!=t}; _i=sp.lambdify(t,_Ir.subs(_s)); _j=sp.lambdify(t,_Ia.subs(_s))
    _g=lambda z: _i(z) if z<s[T] else _j(z-s[T])
    assert all(_g(_c*s[T])<0 for _c in (0,.3,.6,.99)) and all(_g(_c*s[T])>0 for _c in (1.01,1.5,3))
    return bisect(_g,0,3.1*s[T],xtol=1e-13)
_u5=sp.limit(_uT,T,0); _x5=sp.integrate(_u5*sp.exp(-t/tm),(t,0,sp.oo))       # T→0：変化直後の速度と、その後の変位
check(__file__, [('3','Q',_Q), ('3','変位の大きさ',sp.Abs(_x)), ('4','逆転する時刻',_rev), ('5','移動距離',sp.Abs(_x5))], vals=_vals)
_tex=[('3 x',_x,-P1/(B*l)), ('4 u',us,-P1/(B*l*T)*(1-sp.exp(-t*B**2*l**2/(m*R)))), ('5 u',_u5,-B*l*P1/(m*R))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
# 数値積分：磁束の変え方によらず、変位は同じで、電気量の和は 0
for dp in [lambda tt: P1v/.3*np.exp(-tt/.3), lambda tt: P1v*np.pi/4*np.sin(np.pi*tt/2) if tt<2 else 0, lambda tt: P1v if tt<1 else 0.]:
    _s=run(None,dp); assert _ok(_s[0],_x.subs({P1:P1v,B:Bv,l:lv})) and abs(_s[1])<1e-9 and abs(_s[2])<1e-9
