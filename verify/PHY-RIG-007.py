# 改題（2026-12-30）：穴の並んだ棒（A:m, C:2m, B:m）の物理振り子と可逆振り子
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
a,g,x,b=sp.symbols('a g x b',positive=True)
masses=[(1,0),(2,2),(1,4)]          # (質量/m, A からの位置/a)
def T_exact(xv,av=1.0,gv=9.8):
    # 剛体の運動方程式（質点の和）を小振幅で数値積分して周期を測る
    I=sum(mm*((p*av-xv))**2 for mm,p in masses); S=sum(mm*(p*av-xv) for mm,p in masses)
    sgn=np.sign(S); f=lambda t,y:[y[1],-abs(S)*gv*np.sin(y[0])/I]
    ev=lambda t,y:y[1]; ev.direction=1
    s=solve_ivp(f,[0,40],[1e-4,0],events=ev,rtol=1e-12,atol=1e-16)
    return s.t_events[0][1]-s.t_events[0][0]
Tsym=2*sp.pi*sp.sqrt(sp.Add(*[mm*(p*a-x)**2 for mm,p in masses])/(g*sp.Abs(sp.Add(*[mm*(p*a-x) for mm,p in masses]))))
for xv in (0,0.3,1.0,1.7,2.6,3.4,4.0):
    assert abs(T_exact(xv)-float(Tsym.subs({a:1,g:9.8,x:xv})))<1e-6
TA=Tsym.subs(x,0)
sols=sorted(set(float(r) for r in sp.solve(sp.Eq(Tsym.subs({a:1,g:9.8})**2,float(TA.subs({a:1,g:9.8}))**2),x) if 0<=float(r)<=4),)
sols=[r for r in sols if r>1e-9]; assert np.allclose(sols,[1,3,4])
xs=np.linspace(0,1.99,200001); Tv=[float(Tsym.subs({a:1,g:9.8,x:v})) for v in xs[::2000]]
from scipy.optimize import minimize_scalar
r=minimize_scalar(lambda v:T_exact(v),bounds=(0.1,1.9),method='bounded',options={'xatol':1e-9})
xmin=(2-sp.sqrt(2))*a; Tmin=Tsym.subs(x,xmin)
assert abs(r.x-float(xmin.subs(a,1)))<1e-4 and abs(r.fun-float(Tmin.subs({a:1,g:9.8})))<1e-8
# (4) 組 A と x=3a：g = 4π^2 D/T^2
assert abs(float((4*sp.pi**2*3*a/TA**2).subs({a:1,g:9.8}))-9.8)<1e-12
# (5) 2m を G±b に：Σmρ^2 一致
bsol=sp.solve(sp.Eq(2*2*b**2,sum(mm*((p-2)*a)**2 for mm,p in masses)),b)[0]
T2=2*sp.pi*sp.sqrt((2*(2*a+bsol-x)**2+2*(2*a-bsol-x)**2)/(g*sp.Abs(4*(2*a-x))))
for xv in (0,0.5,1.3,3.1): assert abs(float((T2-Tsym).subs({a:1,g:9.8,x:xv})))<1e-12
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{a:0.25,g:9.8,x:0.17},{a:0.6,g:9.8,x:1.9}]
check(__file__,[('1','T',Tsym),('1','T_A',TA),('2','x_1',sols[0]*a),('2','x_2',sols[1]*a),('2','x_3',sols[2]*a),('3','距離',xmin),('3','T_min',Tmin),('5','b',bsol)],vals=vals)
