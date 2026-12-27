# N42-1: Faraday disk as motor with battery then generator charging capacitor
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
B,a,J,R,E,C,t=sp.symbols('B a J R E C t',positive=True)
K=B*a**2/2
# (1) emf by integrating Lorentz-force-balanced field E=w B r
w,rr=sp.symbols('omega r',positive=True)
print('emf =',sp.integrate(w*B*rr,(rr,0,a)))
# (2) motor: J dw/dt = K (E - K w)/R
wf=sp.Function('w')
sol=sp.dsolve(sp.Eq(J*wf(t).diff(t),K*(E-K*wf(t))/R),wf(t),ics={wf(0):0})
print('w(t) =',sp.simplify(sol.rhs))
winf=E/K; print('w_inf =',sp.simplify(winf),' tau =',sp.simplify(J*R/K**2))
Ws=sp.integrate(E*K*(E-K*sol.rhs)/R/K*K/K*1,(t,0,sp.oo))  # battery power E*I, I=(E-Kw)/R
Ws=sp.integrate(E*(E-K*sol.rhs)/R,(t,0,sp.oo)); Heat=sp.integrate(R*((E-K*sol.rhs)/R)**2,(t,0,sp.oo))
print('battery work',sp.simplify(Ws),' heat',sp.simplify(Heat),' ratio',sp.simplify(Heat/Ws))
# (3) capacitor stage: conservation J w + K q = J w_inf ; final K w = q/C
wfin=sp.symbols('w_f'); wfs=sp.solve(sp.Eq(J*wfin+K*C*K*wfin,J*winf),wfin)[0]
print('w_f =',sp.simplify(wfs)); qf=C*K*wfs; print('q_f =',sp.simplify(qf))
H2=sp.simplify(J*winf**2/2-J*wfs**2/2-qf**2/(2*C)); print('heat2 =',sp.factor(H2))
Ceq=J/K**2; print('heat2 vs CeqC/(Ceq+C) E^2/2:',sp.simplify(H2-Ceq*C/(Ceq+C)*E**2/2))
# numeric ODE
vals={B:0.5,a:0.2,J:2e-3,R:0.05,E:1.5,C:0.02}
Kv=float(K.subs(vals)); Jv=vals[J];Rv=vals[R];Ev=vals[E];Cv=vals[C]
s1=solve_ivp(lambda t,y:[Kv*(Ev-Kv*y[0])/Rv/Jv,Rv*((Ev-Kv*y[0])/Rv)**2],[0,50*Jv*Rv/Kv**2],[0,0],rtol=1e-10,atol=1e-12)
print('num w_end',s1.y[0,-1],' formula',float(winf.subs(vals)),' heat1',s1.y[1,-1],' 1/2Jw^2',0.5*Jv*s1.y[0,-1]**2)
def rhs(t,y):
    ww,q,h=y; I=(Kv*ww-q/Cv)/Rv
    return [-Kv*I/Jv,I,Rv*I**2]
s2=solve_ivp(rhs,[0,5],[s1.y[0,-1],0,0],rtol=1e-11,atol=1e-13)
print('num w_f',s2.y[0,-1],' formula',float(wfs.subs(vals)),' q',s2.y[1,-1],float(qf.subs(vals)),' heat2',s2.y[2,-1],float(H2.subs(vals)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*(abs(float(b)) or 1)
_wt=sol.rhs; _w1=sp.limit(_wt,t,sp.oo); _tau=sp.simplify(-_wt.diff(t)/_wt.diff(t,2))
_vals=[{B:.63,a:.27,J:.0031,R:.12,E:1.7,C:.45,w:8.3,t:.9}, {B:1.4,a:.58,J:.047,R:2.3,E:.66,C:3.2,w:2.1,t:1.7}]
check(__file__, [('1','電位差',sp.integrate(w*B*rr,(rr,0,a))), ('2','ω_1',_w1), ('2','τ',_tau), ('3','何倍か',sp.simplify(Heat/Ws))], vals=_vals)
# (2) の時間変化と (4) は、答えの文中の式と比べる
for _n in _vals:
    _B,_a,_J,_R,_E,_C,_t=[_n[q] for q in (B,a,J,R,E,C,t)]; _D=4*_J+_B**2*_a**4*_C
    assert _ok(_wt.subs(_n),2*_E/(_B*_a**2)*(1-np.exp(-_t*_B**2*_a**4/(4*_J*_R))))
    assert _ok(wfs.subs(_n),8*_J*_E/(_B*_a**2*_D)) and _ok(qf.subs(_n),4*_J*_C*_E/_D) and _ok(H2.subs(_n),2*_J*_C*_E**2/_D)
# 数値積分
assert _ok(s1.y[0,-1],_w1.subs(vals)) and _ok(s1.y[1,-1],Heat.subs(vals))
assert _ok(s2.y[0,-1],wfs.subs(vals)) and _ok(s2.y[1,-1],qf.subs(vals)) and _ok(s2.y[2,-1],H2.subs(vals),1e-5)
