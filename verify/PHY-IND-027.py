# K20043-1 verification: electromagnetic swing, vertical vs horizontal field damping
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.signal import argrelextrema
# symbolic average <theta^2 theta'^2>
t,W,th0=sp.symbols('t Omega theta0',positive=True)
th=th0*sp.cos(W*t)
avg=sp.simplify(sp.integrate((th*sp.diff(th,t))**2,(t,0,2*sp.pi/W))/(2*sp.pi/W))
print('<theta^2 theta_dot^2> =',avg)
m,a,g,B,L,R=0.05,0.10,9.8,0.5,0.20,0.010   # gamma=(BL)^2/(mR)
K=(B*L*a)**2/R
W0=np.sqrt(g/a)
print('(BL)^2/(mR)=',(B*L)**2/(m*R),' Omega=',W0)
def run(kind,theta0,tend):
    def rhs(tt,y):
        q,w=y
        f=np.cos(q)**2 if kind=='v' else np.sin(q)**2
        return [w,(-m*g*a*np.sin(q)-K*f*w)/(m*a*a)]
    sol=solve_ivp(rhs,[0,tend],[theta0,0],rtol=1e-10,atol=1e-12,max_step=0.005)
    return sol
# vertical field: exponential decay of energy with tau=mR/(BL)^2
Bsave=B; B=0.05; K=(B*L*a)**2/R
th0v=0.05; sol=run('v',th0v,6.0)
E=0.5*m*a*a*sol.y[1]**2+m*g*a*(1-np.cos(sol.y[0]))
tau=m*R/(B*L)**2
i=np.searchsorted(sol.t,5.0)
print('vertical (B=0.05, weak damping): E(5s)/E0 num',E[i]/E[0],' exp(-t/tau)',np.exp(-sol.t[i]/tau))
B=Bsave; K=(B*L*a)**2/R
# horizontal: amplitude law theta0/sqrt(1+(BL theta0)^2 t/(4mR))
th0h=0.20; tend=200.0; sol=run('h',th0h,tend)
q=sol.y[0]; idx=argrelextrema(q,np.greater)[0]
for tt in (50,100,200):
    j=idx[np.argmin(abs(sol.t[idx]-tt))]
    pred=th0h/np.sqrt(1+(B*L*th0h)**2*sol.t[j]/(4*m*R))
    print(f'horizontal t={sol.t[j]:.1f}: amp num {q[j]:.5f} formula {pred:.5f}')
# half-amplitude times
print('t_half vertical =',2*np.log(2)*m*R/(B*L)**2,' horizontal(theta0=0.10)=',12*m*R/((B*L)**2*0.01),' ratio',6/(np.log(2)*0.01))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_m,_a,_g,_B,_L,_R,_q,_w=sp.symbols('m a g B L R theta omega',positive=True)
_rv=sp.Matrix([_a*sp.sin(_q),0,-_a*sp.cos(_q)]); _vel=_rv.diff(_q)*_w; _ey=sp.Matrix([0,1,0])      # x 水平、y 棒の向き、z 鉛直上向き
def _emf_N(Bvec):
    emf=_L*_vel.cross(Bvec).dot(_ey); F=(emf/_R)*_L*_ey.cross(Bvec)      # 起電力 (v×B)·L、力 IL×B
    return sp.simplify(emf),sp.simplify(_rv.cross(F).dot(_ey))           # 軸のまわりのモーメント
(_e1,_N1),(_e2,_N2)=_emf_N(sp.Matrix([0,0,_B])),_emf_N(sp.Matrix([_B,0,0]))
_W2=sp.solve(sp.Eq(_m*_a**2*W**2,sp.diff(_m*_g*_a*sp.sin(_q),_q).subs(_q,0)),W)[0]                 # 微小振動の角振動数
_av=lambda z: sp.simplify(sp.integrate(z,(t,0,2*sp.pi/W))/(2*sp.pi/W)).subs(W,_W2)
_lead=lambda e_: sp.series(e_,_q,0,2).removeO().subs({_q:th,_w:sp.diff(th,t)})                     # 振れ角の最低次
_En=_m*_g*_a*th0**2/2; _Pw1,_Pw2=_av(_lead(_e1)**2/_R),_av(_lead(_e2)**2/_R)                        # 力学的エネルギーと平均の消費電力
_tau=sp.simplify(_En/_Pw1)
_rate=sp.simplify(_Pw2/sp.diff(_En,th0)/th0**3)      # dθ0/dt=−_rate θ0^3 → 1/θ0^2 が 2_rate ずつ増える
_al=2*_rate*th0**2                                   # θ0 をはじめの振幅とみる
_s0=sp.Symbol('_s0',positive=True)
_h1=sp.solve(sp.Eq(-_s0/(2*_tau),-sp.log(2)),_s0)[0]; _h2=sp.solve(sp.Eq(1+_al*_s0,4),_s0)[0]
_sig=sp.expand(_lead(_e2)); _mode=[n_ for n_ in range(1,6) if any(sp.simplify(sp.integrate(sp.expand(_sig*f_(n_*W*t)),(t,0,2*sp.pi/W)))!=0 for f_ in (sp.sin,sp.cos))]
assert len(_mode)==1                                 # 電圧に含まれる振動は1種類だけ
_vals=[{_m:.057,_a:.13,_g:9.8,_B:.47,_L:.23,_R:.37,_q:.31,_w:2.3,th0:.083}, {_m:.19,_a:.41,_g:9.8,_B:1.3,_L:.36,_R:1.9,_q:.77,_w:1.1,th0:.12}]
check(__file__, [('1','モーメントの大きさ',sp.Abs(_N1)), ('1','τ',_tau), ('2','モーメントの大きさ',sp.Abs(_N2)), ('3','平均の消費電力',_Pw2), ('5','倍率',_mode[0])],
      vals=_vals)
# 記述の欄 (1)〜(4)
_desc=[('起電力(1)',_B*_L*_a*_w*sp.Abs(sp.cos(_q)),sp.Abs(_e1)), ('起電力(2)',_B*_L*_a*_w*sp.Abs(sp.sin(_q)),sp.Abs(_e2)),
       ('α',_B**2*_L**2*th0**2/(4*_m*_R),_al), ('半分になる時間(1)',2*_m*_R*sp.log(2)/(_B*_L)**2,_h1),
       ('半分になる時間(2)',12*_m*_R/(_B*_L*th0)**2,_h2), ('比',6/(th0**2*sp.log(2)),_h2/_h1)]
for _nm,_ans,_got in _desc:
    for _s in _vals: assert _ok(sp.N(sp.sympify(_ans).subs(_s)),sp.N(sp.sympify(_got).subs(_s))), _nm
assert float('%.0e'%float((_h2/_h1).subs(th0,.1)))==9e2
# 数値積分（近似なしの運動方程式）と比べる
_n={_m:m,_a:a,_g:g,_L:L,_R:R}
assert _ok(E[i]/E[0],np.exp(-5.0/float(_tau.subs(_n).subs(_B,.05))),.02)
for tt in (50,100,200):
    j=idx[np.argmin(abs(sol.t[idx]-tt))]; assert _ok(q[j],th0h/np.sqrt(1+float(_al.subs(_n).subs({_B:B,th0:th0h}))*sol.t[j]),2e-3)
