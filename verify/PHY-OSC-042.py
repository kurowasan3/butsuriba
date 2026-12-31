# 改題（2026-12-30）：逆向きに回る2本のローラー上の板
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
M,g,d,mu,V,A,x=sp.symbols("M g d mu' V A x",real=True)
NL,NR=sp.symbols('N_L N_R')
sol=sp.solve([NL+NR-M*g, NL*(d+x)-NR*(d-x)],[NL,NR])
def run(Mv,gv,dv,muv,Vv,Av,sgn,tmax):
    # sgn=+1 内向き：L の表面 +V、R の表面 -V
    def f(t,y):
        X,v=y; nl=Mv*gv*(dv-X)/(2*dv); nr=Mv*gv*(dv+X)/(2*dv)
        F=muv*nl*np.sign(sgn*Vv-v)+muv*nr*np.sign(-sgn*Vv-v)
        return [v,F/Mv]
    return f
Mv,gv,dv,muv,Vv,Av=2.0,9.8,0.5,0.3,3.0,0.2
f=run(Mv,gv,dv,muv,Vv,Av,+1,0)
ev=lambda t,y:y[1]; ev.direction=-1
s=solve_ivp(f,[0,20],[Av,0],events=ev,rtol=1e-11,atol=1e-13,max_step=1e-3,dense_output=True)
Tnum=s.t_events[0][1]-s.t_events[0][0]
Tsym=2*sp.pi*sp.sqrt(d/(mu*g)); N0={M:Mv,g:gv,d:dv,mu:muv,V:Vv,A:Av}
assert abs(Tnum-float(Tsym.subs(N0)))<1e-6
assert abs(np.abs(s.y[1]).max()-float((A*sp.sqrt(mu*g/d)).subs(N0)))<1e-4
# (4) 発熱の平均：数値で1周期積分
t=np.linspace(0,Tnum,200001); y=s.sol(t); X,v=y
P=muv*Mv*gv*(dv-X)/(2*dv)*np.abs(Vv-v)+muv*Mv*gv*(dv+X)/(2*dv)*np.abs(-Vv-v)
Pav=np.trapezoid(P,t)/Tnum; assert abs(Pav-muv*Mv*gv*Vv)<1e-6*muv*Mv*gv*Vv
# (5) 外向き：x=A から 2A
f2=run(Mv,gv,dv,muv,50.0,Av,-1,0); A5=0.1
ev2=lambda t,y:y[0]-2*A5; ev2.terminal=True
s2=solve_ivp(f2,[0,20],[A5,0],events=ev2,rtol=1e-11,atol=1e-13)
v5=sp.sqrt(2*sp.integrate(mu*M*g*x/d,(x,A,2*A))/M)
assert abs(s2.y_events[0][0][1]-float(v5.subs({**N0,A:A5})))<1e-6
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{M:2.0,g:9.8,d:0.5,mu:0.3,V:3.0,A:0.2,x:0.13},{M:0.7,g:9.8,d:1.2,mu:0.45,V:1.1,A:0.5,x:-0.4}]
check(__file__,[('1','N_L',sol[NL]),('1','N_R',sol[NR]),('2','T',Tsym),('3','最大の速さ',A*sp.sqrt(mu*g/d)),('4','平均',mu*M*g*V),('5','(b) 速さ',v5)],vals=vals)
