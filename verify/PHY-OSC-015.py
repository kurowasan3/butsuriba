# M43-1: plate on two rollers (spacing 2l) whose tops lie on an incline of angle theta.
# x: position of G along plate from midpoint O, positive up-slope. Roller1 lower (x=-l), roller2 upper (x=+l).
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
M,g,l,mu,th,x,tt=sp.symbols('M g l mu theta x t_',positive=True)
X=sp.symbols('X',real=True)
N1,N2=sp.symbols('N1 N2')
s=sp.solve([sp.Eq(N1+N2,M*g*sp.cos(th)),sp.Eq(N1*(l+X),N2*(l-X))],[N1,N2]); print('N1,N2',s)
F=mu*s[N1]-mu*s[N2]-M*g*sp.sin(th)   # rollers spinning: friction toward center
Xe=sp.solve(F,X)[0]; print('(1) Xe=',sp.simplify(Xe))
w2=sp.simplify(-sp.diff(F,X)/M); print('(1) omega^2=',w2)
t=sp.symbols('t',positive=True)
# released from rest at X=0: amplitude |Xe|, lowest point 2Xe >= -l
print('(2) cond: tan<=', sp.solve(sp.Eq(2*sp.Abs(Xe).subs(sp.tan(th),t), l),t) if False else 'tan<=mu/2')
v=sp.sqrt(w2)*(-Xe)   # max speed at Xe
a=g*(mu*sp.cos(th)-sp.sin(th))  # deceleration after stop (moving down-slope)
D=sp.simplify(v**2/(2*a)); print('(3) v=',sp.simplify(v),' D=',D)
Dt=sp.simplify((D/l).subs(sp.sin(th),t*sp.cos(th))); print('   D/l in tan:',sp.simplify(Dt))
cond=sp.solve(sp.Eq(-Xe/l+D/l,1).subs(sp.sin(th),t*sp.cos(th)),t); print('(4) boundary tan =',cond)
# numeric: simulate (rollers spinning until first pass of Xe going down, then stop)
gg,ll,muk=9.8,0.5,0.4
for tanv in [0.15,0.2,(2-np.sqrt(2))*0.4-1e-3,(2-np.sqrt(2))*0.4+1e-3]:
    thv=np.arctan(tanv); Xen=-ll*tanv/muk
    def f1(t_,y):
        n1=gg*np.cos(thv)*(ll-y[0])/(2*ll); n2=gg*np.cos(thv)*(ll+y[0])/(2*ll)
        return [y[1], muk*n1-muk*n2-gg*np.sin(thv)]
    ev=lambda t_,y: y[0]-Xen; ev.terminal=True; ev.direction=-1
    r=solve_ivp(f1,[0,10],[0,0],events=ev,rtol=1e-12,atol=1e-14)
    y0=r.y_events[0][0]
    def f2(t_,y): return [y[1], muk*gg*np.cos(thv)-gg*np.sin(thv)]   # moving down: total friction up
    ev2=lambda t_,y: y[1]; ev2.terminal=True
    r2=solve_ivp(f2,[0,10],y0,events=ev2,rtol=1e-12,atol=1e-14)
    xf=r2.y_events[0][0][0]
    sub={g:gg,l:ll,mu:muk,th:thv}
    print(f'tan={tanv:.4f} v={y0[1]:.5f} th v={-float(v.subs(sub)):.5f}  final X={xf:.5f} th={float((Xe-D).subs(sub)):.5f}  falls={xf<-ll}')
# symbolic boundary using tan form
T_=sp.symbols('T',positive=True)
Dl=sp.simplify(D.subs(th,sp.atan(T_))/l); print('D/l =',sp.factor(Dl), ' expected', sp.simplify(Dl-T_**2/(2*mu*(mu-T_))))
print('(4) boundary roots:',sp.solve(sp.Eq(T_/mu+T_**2/(2*mu*(mu-T_)),1),T_))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_x=sp.Symbol('x',real=True); _k=sp.symbols('_k',positive=True)                    # _k = tanθ
_vals=[{M:1.7,g:9.8,l:.63,mu:.37,th:.23,_x:-.21}, {M:.6,g:9.8,l:1.4,mu:.58,th:.31,_x:.77}]
_T=2*sp.pi/sp.sqrt(-sp.diff(F,X)/M)
check(__file__, [('1','N_1',s[N1].subs(X,_x)), ('1','N_2',s[N2].subs(X,_x)), ('2','x_0',Xe), ('2','T',_T)], vals=_vals)
_tn=lambda f:sp.simplify(sp.expand(f/(M*g*sp.cos(th))).subs(sp.sin(th),_k*sp.cos(th)))
_Fk=_tn(F); _Z=sp.symbols('_Z',real=True)                    # Mg cosθ で割った力（tanθ=_k）
_x0k=sp.solve(_Fk,X)[0]
_lo=[_z for _z in sp.solve(sp.integrate(_Fk,(X,0,_Z)),_Z) if _z!=0][0]            # (3) 0 から静かに出て折り返す点
_b3=sp.solve(sp.Eq(_lo,-l),_k)[0]
_E=sp.integrate(_Fk,(X,0,_x0k)); _xs=_x0k-_E/(mu-_k)         # (4) x0 までの仕事を、一定の合力 μ-tanθ で使い切る
_b4=[_z for _z in sp.solve(sp.Eq(_xs,-l),_k) if (_z/mu).subs(mu,1)<1][0]
_tex=[('3 境界',_b3,mu/2), ('4 境界',_b4,(2-sp.sqrt(2))*mu)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
def _sim(tn,stop):                                           # 落ちるか（x が -l より下に出るか）を数値積分で見る
    c=np.cos(np.arctan(tn)); _p=-ll*tn/muk
    def f(t_,y,on): return [y[1], gg*c*((-muk*y[0]/ll if on else muk)-tn)]
    e1=lambda t_,y,on:y[0]-_p; e1.terminal=True; e1.direction=-1
    e2=lambda t_,y,on:y[1]; e2.terminal=True; e2.direction=1
    q=solve_ivp(f,[0,20],[0,0],args=(True,),events=e1 if stop else e2,rtol=1e-11,atol=1e-13)
    if stop: q=solve_ivp(f,[0,20],q.y[:,-1],args=(False,),events=e2,rtol=1e-11,atol=1e-13)
    assert q.status==1; return q.y[0,-1]<-ll
for _st,_bd in ((False,_b3),(True,_b4)):
    _z=float(_bd.subs(mu,muk)); assert not _sim(.998*_z,_st) and _sim(1.002*_z,_st)    # 境界より小さければ落ちず、大きければ落ちる
assert _ok(y0[1],-v.subs(sub)) and _ok(xf,(_xs.subs(_k,tanv)).subs(sub)) and xf<-ll
