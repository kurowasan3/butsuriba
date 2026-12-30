# J120-1 verification: solar cell + C + R in parallel; light on then off
import sympy as sp
import numpy as np
from scipy.integrate import solve_ivp
R,C,V0,t = sp.symbols('R C V_0 t', positive=True)
r = R; sP = 2*V0/R          # given: r = R, sP*R = 2 V0
# phase 1: current source sP into R||C
V1t = sP*R*(1-sp.exp(-t/(R*C)))
t1 = sp.solve(sp.Eq(V1t, V0), t)[0]; print('t1 =', sp.simplify(t1))
# phase 2: I = sP - (V-V0)/r
Vinf = sp.solve(sp.Eq(sP - (sp.Symbol('X')-V0)/r, sp.Symbol('X')/R), sp.Symbol('X'))[0]
print('V_inf =', Vinf, ' tau2 = C*rR/(r+R) =', sp.simplify(C*r*R/(r+R)))
Iinf = sp.simplify(sP - (Vinf-V0)/r); print('I_cell inf =', Iinf)
# light off: I = -(V-V0)/r for V>V0 ; else 0
Itjump = sp.simplify(-(Vinf-V0)/r); print('cell current just after off =', Itjump)
Vt = V0*R/(r+R); tau_a = C*r*R/(r+R)
ta = sp.solve(sp.Eq(Vt + (Vinf-Vt)*sp.exp(-t/tau_a), V0), t)[0]; print('time to reach V0 after off =', sp.simplify(ta))
Qtot = C*(Vinf-V0)
# Q_R - Q_cell = int (V/R - (V-V0)/r) dt = V0/R * ta (since r=R)
diff = V0/R*ta
QR = sp.simplify((Qtot+diff)/2); Qc = sp.simplify((Qtot-diff)/2)
print('Q_R =', QR, ' Q_cell =', Qc)
# direct integration check
Va = Vt + (Vinf-Vt)*sp.exp(-t/tau_a)
print('integral check Q_R:', sp.simplify(sp.integrate(Va/R,(t,0,ta)) - QR), ' Q_cell:', sp.simplify(sp.integrate((Va-V0)/r,(t,0,ta)) - Qc))

# numerical: piecewise ODE
Rn, Cn, V0n = 1.0, 1.0, 1.0; rn = Rn; sPn = 2*V0n/Rn
def cell(V, light):
    s = sPn if light else 0.0
    return s if V <= V0n else s - (V-V0n)/rn
toff = 20.0
def f(tt, y, light): return [(cell(y[0],light) - y[0]/Rn)/Cn, cell(y[0],light) if not light else 0.0, (y[0]/Rn) if not light else 0.0]
ev = lambda tt,y,l: y[0]-V0n
s1 = solve_ivp(lambda tt,y: f(tt,y,True), [0,toff], [0,0,0], events=lambda tt,y: y[0]-V0n, rtol=1e-11, atol=1e-13, max_step=1e-3)
print('numeric t1 =', s1.t_events[0][0], ' formula', float(t1.subs({R:1,C:1})))
print('numeric V before off =', s1.y[0,-1], ' formula', float(Vinf.subs(V0,1)))
evb = lambda tt,y: y[0]-V0n; evb.terminal=True; evb.direction=-1
s2 = solve_ivp(lambda tt,y: f(tt,y,False), [0,10], [s1.y[0,-1],0,0], events=evb, rtol=1e-11, atol=1e-13, max_step=1e-3)
print('numeric time to V0 after off =', s2.t_events[0][0], ' formula', float(ta.subs({R:1,C:1})))
print('numeric Q_R, Q_cell(absorbed) =', s2.y_events[0][0][2], -s2.y_events[0][0][1], ' formula', float(QR.subs({C:1,V0:1})), float(Qc.subs({C:1,V0:1})))

# 登録した答えとの照合（C dV/dt=I-V/R を、太陽電池の式と光の強さから区間ごとに解き直す）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_v=sp.symbols('v',positive=True)
def _cell(light,high): return (2*V0/R if light else 0)-((_v-V0)/R if high else 0)      # r=R、sP0=2V0/R
def _run(light,high,v0):                                  # 初めの電圧 v0 からの V(t)、時定数、行き先
    f=sp.expand((_cell(light,high)-_v/R)/C); k=-sp.diff(f,_v); vi=sp.solve(f,_v)[0] if f.subs(_v,0)!=0 else sp.Integer(0)
    w=vi+(v0-vi)*sp.exp(-k*t); assert sp.simplify(sp.diff(w,t)-f.subs(_v,w))==0
    return w,sp.simplify(1/k),vi
_hit=lambda w: sp.simplify(sp.solve(sp.Eq(w,V0),t)[0])
_a,_ta,_ea=_run(1,0,sp.Integer(0)); _T1=_hit(_a)          # 充電、V<V0
_b,_tb,_eb=_run(1,1,V0)                                   # 充電、V>V0（t は t1 から）
_c,_tc,_ec=_run(0,1,_eb); _T2=_hit(_c)                    # 遮光、V>V0
_d,_td,_ed=_run(0,0,V0)                                   # 遮光、V<V0（t は t2 から）
assert (_ea-V0).is_positive and (_eb-V0).is_positive and (V0-_ec).is_positive       # どの区間も V0 を1回だけ横切る（または横切らない）
_on=_cell(0,1).subs(_v,_c)                                # 遮光後の太陽電池の電流
_qR=sp.integrate(sp.expand(_c/R),(t,0,_T2)); _qS=sp.integrate(sp.expand(-_on),(t,0,_T2)); _qall=_qR+sp.integrate(_d/R,(t,0,sp.oo))
assert sp.simplify(_qR+_qS-C*(_eb-V0))==0 and sp.simplify(_qall+_qS-C*_eb)==0       # 流れ出た電気量の収支
_sets=[{R:1.7,C:.43,V0:2.9},{R:.62,C:3.1,V0:.77}]
check(__file__, [('1','t_1',_T1),('2','V_∞',_eb),('3','t_2',_T2),('4','Q_R',_qR),('4','Q_S',_qS),('5','電気量の合計',_qall)], vals=_sets)
_x=.37*R*C                                                # V(t) を比べる時刻（区間の初めから）
_tex=[('2 V(t)',_b.subs(t,_x),sp.Rational(3,2)*V0-V0/2*sp.exp(-2*_x/(R*C))),('2 I∞',_cell(1,1).subs(_v,_eb),3*V0/(2*R)),('2 時定数 前',_ta,R*C),
      ('2 時定数 後',_tb,R*C/2),('3 直後の電流',_on.subs(t,0),-V0/(2*R)),('5 V(t)',_d.subs(t,_x),V0*sp.exp(-_x/(R*C))),('5 時定数',_td,R*C)]
for _m,_p,_q in _tex:                                     # 名前、計算、答え
    for _s in _sets: assert abs(float(sp.sympify(_p).subs(_s))/float(sp.sympify(_q).subs(_s))-1)<1e-9, _m
# 上の数値積分（R=C=V0=1）とも比べる
_n=lambda w,**k: float(sp.sympify(w).subs({R:1,C:1,V0:1,**{t:k.get('at',0)}}))
for _g,_h in ((s1.t_events[0][0],_n(_T1)),(s1.y[0,-1],_n(_eb)),(np.interp(1.2,s1.t,s1.y[0]),_n(_b,at=1.2-_n(_T1))),(s2.t_events[0][0],_n(_T2)),
              (s2.y_events[0][0][2],_n(_qR)),(-s2.y_events[0][0][1],_n(_qS))): assert abs(_g/_h-1)<1e-6
print('PHY-DCC-014：記述の式',len(_tex),'個と一致')
