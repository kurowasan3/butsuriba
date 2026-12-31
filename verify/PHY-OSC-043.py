# 改題（2026-12-30）：モーターで回す軽い棒の先の小球
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,g,R,v,th,u=sp.symbols('m g R v theta u',positive=True)
t=sp.symbols('t',real=True)
w=v/R; pos=sp.Matrix([R*sp.cos(w*t),R*sp.sin(w*t)])
acc=pos.diff(t,2); Frod=m*acc-sp.Matrix([0,-m*g])           # 棒の力 = m a - 重力
F_at=lambda ang: Frod.subs(t,ang/w)
Ftop=F_at(sp.pi/2); inward_top=sp.simplify(-Ftop[1])             # 最高点で O 向き（下向き）成分
F0=F_at(0); mag0=sp.sqrt(sp.simplify(F0.dot(F0))); tan_a=sp.simplify(F0[1]/(-F0[0]))
# τ：小球が棒の先端におよぼす力 -Frod の O まわりのモーメントを打ち消す
Fth=F_at(th); P=pos.subs(t,th/w); tau=sp.simplify(-(P[0]*(-Fth[1])-P[1]*(-Fth[0])))
assert sp.simplify(tau-m*g*R*sp.cos(th))==0
# (4) 数値：電源を切った後の自由運動（棒：位置は常に円周上）、糸：張力<0 で外れる
def over(u0,string):
    def f(t,y):
        ph,om=y; return [om,-(g_/R_)*np.cos(ph)]
    def slack(t,y):
        ph,om=y; return m_*R_*om**2-m_*g_*np.sin(ph)   # 張力 = m R ω^2 - m g sinφ（φ：水平右から）
    slack.terminal=True; slack.direction=-1
    top=lambda t,y:y[0]-np.pi/2-1e-9; top.terminal=True
    s=solve_ivp(f,[0,50],[-np.pi/2,u0/R_],events=[top]+([slack] if string else []),rtol=1e-11,atol=1e-13,max_step=1e-3)
    return len(s.t_events[0])>0
m_,g_,R_=1.0,9.8,0.8
ub=float(2*sp.sqrt(g*R).subs({g:g_,R:R_})); us=float(sp.sqrt(5*g*R).subs({g:g_,R:R_}))
assert over(ub*1.001,False) and not over(ub*0.999,False)
assert over(us*1.001,True) and not over(us*0.999,True)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{m:0.3,g:9.8,R:0.8,v:2.1,th:0.7},{m:1.7,g:9.8,R:1.5,v:5.3,th:2.4}]
check(__file__,[('1','中心向きの成分',inward_top),('2','大きさ',mag0),('2','tan(α)',tan_a),('3','τ',tau),('3','最大値',tau.subs(th,0)),
  ('4','棒の場合',sp.sqrt(4*g*R)),('4','糸の場合',sp.sqrt(4*g*R+g*R))],vals=vals)
assert max(float(tau.subs({m:.3,g:9.8,R:.8,th:a})) for a in np.linspace(0,6.28,6281))<=0.3*9.8*0.8+1e-12
