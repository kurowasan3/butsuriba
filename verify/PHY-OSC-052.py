# 改題（2026-12-30）：動くベルト上のばね付き物体のスティック・スリップ
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,g,k,mu,mu2,V=sp.symbols("m g k mu mu' V",positive=True)
x=sp.symbols('x',real=True)
x0=sp.solve(k*x-mu*m*g,x)[0]; xc=sp.solve(-k*x+mu2*m*g,x)[0]; w=sp.sqrt(k/m)
A=sp.sqrt((x0-xc)**2+V**2/w**2)
x2=sp.solve(sp.Eq((x-xc)**2,(x0-xc)**2),x); x2=[r for r in x2 if sp.simplify(r-x0)!=0][0]
def cycle(mv,gv,kv,mus,muk,Vv,tmax):
    # 付着・すべりを状態で切り替えて数値で追う
    t,X,stick=0.0,0.0,True; events=[]
    while t<tmax:
        if stick:
            xs=mus*mv*gv/kv; dt=(xs-X)/Vv; t+=dt; X=xs; stick=False; events.append(('slip',t,X))
        else:
            f=lambda tt,y:[y[1],(-kv*y[0]+muk*mv*gv*np.sign(Vv-y[1]+1e-300))/mv]
            ev=lambda tt,y:y[1]-Vv; ev.terminal=True; ev.direction=1
            s=solve_ivp(f,[0,100],[X,Vv*(1-1e-12)],events=ev,rtol=1e-12,atol=1e-14,max_step=1e-3)
            t+=s.t_events[0][0]; X=s.y_events[0][0][0]
            assert abs(kv*X)<=mus*mv*gv          # 再付着できる
            stick=True; events.append(('stick',t,X))
    return events
mv,gv,kv,mus,muk=1.2,9.8,30.0,0.6,0.35
Vv=float((sp.sqrt(3)*(mu-mu2)*g*sp.sqrt(m/k)).subs({m:mv,g:gv,k:kv,mu:mus,mu2:muk}))
ev=cycle(mv,gv,kv,mus,muk,Vv,8)
slips=[e[1] for e in ev if e[0]=='slip']; Tn=slips[2]-slips[1]
Tsym=(sp.Rational(5,3)*sp.pi+2*sp.sqrt(3)/3)*sp.sqrt(m/k)
NN={m:mv,g:gv,k:kv,mu:mus,mu2:muk,V:Vv}
assert abs(Tn-float(Tsym.subs(NN)))<1e-6, (Tn,float(Tsym.subs(NN)))
assert abs([e[2] for e in ev if e[0]=='stick'][0]-float(x2.subs(NN)))<1e-6
assert abs(slips[0]-float((x0/V).subs(NN)))<1e-12
# (6) μ'=μ：中心 x0 を速さ V で出発 → 振幅 V/ω の単振動（数値）
f=lambda tt,y:[y[1],(-kv*y[0]+mus*mv*gv)/mv]
s=solve_ivp(f,[0,3],[mus*mv*gv/kv,Vv],rtol=1e-12,atol=1e-14,max_step=1e-3)
assert np.all(s.y[1]<=Vv+1e-9) and abs(s.y[0].max()-mus*mv*gv/kv-float((V/w).subs(NN)))<1e-6
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{m:1.2,g:9.8,k:30.0,mu:0.6,mu2:0.35,V:0.7},{m:0.4,g:9.8,k:5.0,mu:0.8,mu2:0.2,V:1.9}]
check(__file__,[('1','x_0',x0),('1','時刻',x0/V),('2','x_c',xc),('2','ω',w),('3','A',A),('4','x_2',x2),('5','T',Tsym),('6','振幅',V/w),('6','周期',2*sp.pi/w)],vals=vals)
