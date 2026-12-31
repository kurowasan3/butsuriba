# 改題（2026-12-30）：落下カプセルを受け止める緩衝ばね
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,g,k,h=sp.symbols('m g k h',positive=True)
def sim(mm,gg,kk,hh):
    # y：受け板の位置から上向き。y<0 でばねの力 -k y
    def f(t,Y): y,v=Y; return [v,-gg+(-kk*y/mm if y<0 else 0)]
    ev=lambda t,Y:Y[1]; ev.direction=1; ev.terminal=True   # 最下点
    s=solve_ivp(f,[0,50],[hh,0],events=ev,rtol=1e-11,atol=1e-13,max_step=1e-3)
    y=s.y[0]; v=s.y[1]; acc=np.array([f(0,[a,b])[1] for a,b in zip(y,v)])
    i=np.argmax(np.abs(v)); return np.sqrt(2*gg*hh), -y[i], abs(v[i]), -s.y_events[0][0][0], np.abs(acc).max()
N=[{m:1.3,g:9.8,k:40.0,h:0.7},{m:60.0,g:9.8,k:588.0,h:7.5}]
x=sp.symbols('x',positive=True)
s_sym=max(sp.solve(sp.Eq(m*g*(h+x),k*x**2/2),x),key=lambda e:float(e.subs(N[0])))
x1=m*g/k; vmax=sp.sqrt(2*g*h+2*g*x1-k*x1**2/m); amax=k*s_sym/m-g
for n in N:
    v0,xm,vm,sm,am=sim(*[float(n[q]) for q in (m,g,k,h)])
    assert abs(xm-float(x1.subs(n)))<5e-3 and abs(vm-float(vmax.subs(n)))<1e-4 and abs(sm-float(s_sym.subs(n)))<1e-6 and abs(am-float(amax.subs(n)))<1e-4
# (3)
kk=sp.solve(sp.Eq(amax.subs({m:60,g:sp.Rational(49,5),h:sp.Rational(15,2)}),4*sp.Rational(49,5)),k)[0]
n3={m:60,g:9.8,h:7.5,k:kk}
# (4)(b) 一定の減速 4g：v0^2=2(4g)L
L=sp.symbols('L',positive=True); Lb=sp.solve(sp.Eq(2*g*h,2*4*g*L),L)[0]
for kv in (1e-3,1e-1,1,10,1e3): assert float(amax.subs({m:1,g:9.8,h:1,k:kv}))>9.8
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{m:1.3,g:9.8,k:40.0,h:0.7},{m:0.5,g:9.8,k:3.0,h:2.2}]
check(__file__,[('1','(a) v_0',sp.sqrt(2*g*h)),('1','(b) x_1',x1),('1','(b) v_max',vmax),('2','(a) s',s_sym),('2','(b) a_max',sp.simplify(amax)),('4','(b) 距離',Lb)],vals=vals,skip={('3','k'):'丸めた数値なので次の check で比べる',('3','s'):'同上',('3','v_max'):'同上'})
check(__file__,[('3','k',kk),('3','s',s_sym.subs(n3)),('3','v_max',vmax.subs(n3))],tol=5e-3,skip={('1','(a) v_0'):'文字式は上で比べた',('1','(b) x_1'):'同上',('1','(b) v_max'):'同上',('2','(a) s'):'同上',('2','(b) a_max'):'同上',('4','(b) 距離'):'同上'})
