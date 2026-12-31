# 改題（2026-12-30）：回転台にのせた箱のすべりと転倒
import sympy as sp, numpy as np
M,g,r,w,b,h,mu,beta,t=sp.symbols('M g r omega b h mu beta t',positive=True)
# 床（慣性系）で：G は半径 r の円運動。箱の鉛直姿勢を保つ → G まわりのモーメント 0
f_in=M*w**2*r                       # 必要な向心力 = 摩擦力
x=sp.symbols('x',real=True)
xs=sp.solve(sp.Eq(M*g*x,f_in*h/2),x)[0]
ws=sp.solve(sp.Eq(f_in,mu*M*g),w)[0]; wt=sp.solve(sp.Eq(xs,b/2),w)[0]
# 先に倒れる条件：wt<ws を数値で
for mv,bv,hv in ((0.8,0.3,0.5),(0.4,0.3,0.5),(0.61,0.3,0.5)):
    n={g:9.8,r:2.0,mu:mv,b:bv,h:hv}; assert (float(wt.subs(n))<float(ws.subs(n)))==(mv>bv/hv)
# (3) 角加速度：慣性系での加速度 a = (-ω^2 r, β r)（半径内向き・接線）
ax=-(beta*t)**2*r; ay=beta*r; fmag=M*sp.sqrt(ax**2+ay**2)
from scipy.optimize import brentq
for n in ({M:2,g:9.8,r:1.5,mu:0.5,beta:1.2},{M:1,g:9.8,r:0.4,mu:0.3,beta:3.0}):
    tsn=brentq(lambda tt:float((fmag-mu*M*g).subs(n).subs(t,tt)),0,100)
    ts=(1/beta)*sp.sqrt(sp.sqrt(mu**2*g**2/r**2-beta**2))
    assert abs(tsn-float(ts.subs(n)))<1e-9
    tanpsi=float((ay/(-ax)).subs(n).subs(t,tsn)); assert abs(tanpsi-float((beta*r/sp.sqrt(mu**2*g**2-beta**2*r**2)).subs(n)))<1e-9
f0=fmag.subs(t,0)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{M:2,g:9.8,r:1.5,mu:0.5,beta:1.2,w:1.3,b:0.3,h:0.5},{M:1,g:9.8,r:0.4,mu:0.3,beta:3.0,w:2.2,b:0.2,h:0.9}]
check(__file__,[('1','摩擦力の大きさ',f_in),('1','ずれ',xs),('2','ω_s',ws),('2','ω_t',wt),('3','(a) 大きさ',f0),('3','(b) t_s',ts),('3','(b) tan(ψ)',beta*r/sp.sqrt(mu**2*g**2-beta**2*r**2))],vals=vals)
