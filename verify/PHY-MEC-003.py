# 改題（2026-12-30）：流入 Q 一定、底と側面（高さ a）の2つの穴。落ち着く水深と、ずれが戻る時定数
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
Q,s,g,S,h1,a=sp.symbols('Q s g S h_1 a',positive=True)
def run(Qv,sv,gv,Sv,av,h0,T):
    def f(t,y):
        h=y[0]; out=sv*np.sqrt(2*gv*max(h,0))+(sv*np.sqrt(2*gv*(h-av)) if h>av else 0)
        return [(Qv-out)/Sv]
    return solve_ivp(f,[0,T],[h0],rtol=1e-12,atol=1e-14,dense_output=True)
def numbers(Qv,sv,gv,Sv,av):
    h1v=brentq(lambda h:sv*np.sqrt(2*gv*h)-Qv,1e-9,1e6)
    h2v=brentq(lambda h:sv*np.sqrt(2*gv*h)+sv*np.sqrt(2*gv*(h-av))-Qv,av,h1v) if av<h1v else h1v
    # 時定数：平衡から小さくずらして数値積分し、ずれの対数の傾きを測る
    def tau(heq,a_):
        x0=1e-6*heq; sol=run(Qv,sv,gv,Sv,a_,heq+x0,1.0)
        def x(t): return sol.sol(t)[0]-heq
        # 予想の時定数の程度の時間だけ見る
        tt=1e-3; return -tt/np.log(x(tt)/x0)
    t1=tau(h1v,1e9); t2=tau(h2v,av)
    return h1v,h2v,t1,t2
sets=[{Q:2.0e-4,s:1.0e-4,g:9.8,S:0.05,'a':0.05},{Q:3.0e-4,s:2.0e-4,g:9.8,S:0.02,'a':0.08}]
res=[]
for d in sets:
    h1v,h2v,t1,t2=numbers(d[Q],d[s],d[g],d[S],d['a']); res.append((h1v,h2v,t1,t2))
    assert abs(h2v-(h1v+d['a'])**2/(4*h1v))<1e-9*h1v
    assert abs(t1-2*d[S]*h1v/d[Q])<1e-3*t1 and abs(t2-d[S]*(h1v**2-d['a']**2)/(2*d[Q]*h1v))<1e-3*t2, (t1,t2)
# a >= h1 では h1 に落ち着く
d=sets[0]; h1v=d[Q]**2/(2*d[g]*d[s]**2); sol=run(d[Q],d[s],d[g],d[S],1.2*h1v,0.0,2000); assert abs(sol.y[0][-1]-h1v)<1e-6*h1v
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[]
for d,(h1v,h2v,t1,t2) in zip(sets,res):
    vals.append({Q:d[Q],s:d[s],g:d[g],S:d[S],a:d['a'],h1:h1v})
num=lambda i: (lambda v: [r for d_,r in zip(vals,res) if d_ is v][0][i])
check(__file__,[('1','h_1',Q**2/(2*g*s**2)),('2','τ_1',num(2)),('3','h_2',num(1)),('4','τ_2',num(3)),('4','τ_2/τ_1',lambda v:num(3)(v)/num(2)(v))],vals=vals,tol=2e-3)
