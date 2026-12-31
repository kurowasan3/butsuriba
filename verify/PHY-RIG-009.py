# 改題（2026-12-30）：バンクを走る自転車
import sympy as sp, numpy as np
m,g,R,v,al,mu=sp.symbols('m g R v alpha mu',positive=True)
# 水平(中心向き +X)・鉛直(上 +Y) 成分で解く
n_hat=sp.Matrix([sp.sin(al),sp.cos(al)])     # 路面の法線（上向き、中心側に傾く）
t_dn=sp.Matrix([sp.cos(al),-sp.sin(al)])      # 路面に沿って斜面の下向き（中心向き）
N,f=sp.symbols('N f')
eq=N*n_hat+f*t_dn+sp.Matrix([0,-m*g])-sp.Matrix([m*v**2/R,0])
sol=sp.solve(list(eq),[N,f])
F=sol[N]*n_hat+sol[f]*t_dn
tanth=sp.simplify(F[0]/F[1])                  # 作用線が G を通る：車体の傾き
v0=sp.sqrt(sp.solve(sp.Eq(sol[f].subs(v,sp.sqrt(sp.Symbol('w',positive=True))),0),sp.Symbol('w',positive=True))[0])
# (4) 数値で境界を探す
def ok(vv,n): return abs(float(sol[f].subs(n).subs(v,vv)))<=float((mu*sol[N]).subs(n).subs(v,vv))
from scipy.optimize import brentq
vmax=sp.sqrt(g*R*(sp.sin(al)+mu*sp.cos(al))/(sp.cos(al)-mu*sp.sin(al))); vmin=sp.sqrt(g*R*(sp.sin(al)-mu*sp.cos(al))/(sp.cos(al)+mu*sp.sin(al)))
for n in ({m:60,g:9.8,R:20,al:0.6,mu:0.4},{m:80,g:9.8,R:35,al:0.75,mu:0.2}):
    h=lambda vv:float((sp.Abs(sol[f])-mu*sol[N]).subs(n).subs(v,vv))
    V0=float(v0.subs(n)); assert h(V0)<0
    hi=brentq(h,V0,10*V0); lo=brentq(h,1e-6,V0)
    assert abs(hi-float(vmax.subs(n)))<1e-8 and abs(lo-float(vmin.subs(n)))<1e-8
# (5) 見かけの重力（v0）
geff=sp.sqrt(g**2+(v0**2/R)**2); assert all(abs(float((geff-g/sp.cos(al)).subs({g:9.8,R:3,al:a_})))<1e-12 for a_ in (0.2,0.7,1.3))
geff_dir=sp.Matrix([-v0**2/R,-g]); assert all(abs(float((geff_dir[0]*n_hat[1]-geff_dir[1]*n_hat[0]).subs({g:9.8,R:3,al:a_})))<1e-12 for a_ in (0.2,0.7,1.3))   # 路面に垂直
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{m:60,g:9.8,R:20,al:0.6,mu:0.4,v:9.0},{m:80,g:9.8,R:35,al:0.75,mu:0.2,v:21.0}]
check(__file__,[('1','v_0',v0),('2','N',sol[N]),('2','f',sol[f]),('3','tan(θ)',tanth),('4','v_max',vmax),('4','v_min',vmin),('5','見かけの重力の大きさ',geff)],vals=vals)
