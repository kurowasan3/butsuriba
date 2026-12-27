import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
M,m,g,th,h,k,D,V0=sp.symbols('M m g theta h k D V0',positive=True)
# phase A
a=g*sp.tan(th); F=(M+m)*a; N0=m*g/sp.cos(th)
# after cut: unknowns A (Q accel, +right), s'' (rel along slope down-right), N
A,s2,N=sp.symbols('A s2 N')
# ball floor accel = (A + s2 cos, -s2 sin); normal on ball N(sin,cos)
eqs=[sp.Eq(m*(A+s2*sp.cos(th)),N*sp.sin(th)), sp.Eq(m*(-s2*sp.sin(th)),N*sp.cos(th)-m*g), sp.Eq(M*A,-N*sp.sin(th))]
sol=sp.solve(eqs,[A,s2,N],dict=True)[0]
print('N1',sp.simplify(sol[N]),' ratio',sp.simplify(sol[N]/N0))
print('A',sp.simplify(sol[A]),' s2',sp.simplify(sol[s2]))
arel=sp.simplify(sol[s2]); print('arel check',sp.simplify(arel-g*sp.sin(th)*(M+m)/(M+m*sp.sin(th)**2)))
ts=sp.sqrt(2*(h/sp.sin(th))/arel)
u=sp.sqrt(2*g*h*(M+m)/M)
ttot=2*ts+2*D/u+sp.pi*sp.sqrt(m*M/(k*(M+m)))
print('ts',sp.simplify(ts))
# numeric check of slope phase and curve via momentum+energy
vals={M:3.0,m:1.0,g:9.8,th:np.radians(30),h:0.5,k:200.0,D:0.4,V0:1.2}
Mv,mv,gv,tv,hv,kv,Dv,V0v=[float(vals[x]) for x in (M,m,g,th,h,k,D,V0)]
# Lagrangian ODE: X (Q pos), s (rel along slope)
def rhs(t,y):
    X,s,Xd,sd=y
    Mat=np.array([[Mv+mv, mv*np.cos(tv)],[np.cos(tv), 1.0]])
    b=np.array([0.0, gv*np.sin(tv)])
    Xdd,sdd=np.linalg.solve(Mat,b); return [Xd,sd,Xdd,sdd]
L=hv/np.sin(tv)
ev=lambda t,y:y[1]-L; ev.terminal=True
sol_=solve_ivp(rhs,[0,5],[0,0,V0v,0],events=ev,rtol=1e-11,atol=1e-12)
tsn=sol_.t_events[0][0]; print('ts numeric',tsn,' formula',float(ts.subs(vals)))
X,s,Xd,sd=sol_.y_events[0][0]
vbx=Xd+sd*np.cos(tv); vby=-sd*np.sin(tv)
P=Mv*Xd+mv*vbx; E=0.5*Mv*Xd**2+0.5*mv*(vbx**2+vby**2)
# after curve: horizontal velocities vp,VQ with same P,E (ball at h=0)
vcm=P/(Mv+mv); Ecm=E-0.5*(Mv+mv)*vcm**2; mu=Mv*mv/(Mv+mv)
print('u from P,E',np.sqrt(2*Ecm/mu),' formula',float(u.subs(vals)), ' vcm',vcm)
# spring phase numeric: relative coordinate
def sp_rhs(t,y):
    xr,vr=y; return [vr,-kv*max(xr,0)/mu]
ev2=lambda t,y:y[0]+1e-12; ev2.terminal=True; ev2.direction=-1
ss=solve_ivp(sp_rhs,[0,5],[0,float(u.subs(vals))],events=ev2,rtol=1e-11,atol=1e-13,max_step=1e-3)
print('spring time',ss.t_events[0][0],' formula',np.pi*np.sqrt(mu/kv),' Xmax',ss.y[0].max(),' formula',np.sqrt(2*mv*gv*hv/kv))
tt=float(ttot.subs(vals)); print('total t',tt,' Q disp',V0v*tt)
print('F',float(F.subs(vals)),' N1/N0',float((sol[N]/N0).subs(vals)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
# (1) P が Q に対して静止：上の運動方程式で s2=0（Q には F も加わる）
_F,_u,_X,_hh=sp.symbols('_F _u _X _hh',positive=True)
_a=sp.solve([e_.subs(s2,0) for e_ in eqs[:2]],[A,N],dict=True)[0]
_F1=(M+m)*_a[A]
# (3) 水平の運動量と力学的エネルギー，(4)(5) 相対運動（換算質量）
_p,_q=sp.symbols('_p _q')
_z=sp.solve([sp.Eq(m*_p+M*_q,(M+m)*V0),sp.Eq(_p-_q,_u)],[_p,_q])
_us=sp.solve(sp.Eq((M+m)*V0**2/2+m*g*h,sp.expand(m*_z[_p]**2/2+M*_z[_q]**2/2)),_u)[0]
_m=M*m/(M+m)
_Xs=sp.solve(sp.Eq(k*_X**2/2,_m*_us**2/2),_X)[0]
_h5=sp.solve(sp.Eq((M+m)*V0**2/2+m*g*h,(M+m)*V0**2/2+m*g*_hh),_hh)[0]      # 相対静止のとき，ともに速度 V0
_t1=2*sp.sqrt(2*(h/sp.sin(th))/sol[s2])+2*D/_us+sp.pi*sp.sqrt(_m/k)
_v=[{M:3.1,m:1.3,g:9.8,th:.53,h:.57,k:210,D:.43,V0:1.2}, {M:.9,m:1.7,g:9.8,th:.91,h:1.3,k:57,D:1.1,V0:2.3}]
check(__file__, [('1','F',_F1), ('1','N_0',_a[N]), ('2','N_1',sol[N]), ('2','N_1/N_0',sol[N]/_a[N]), ('2','Q の加速度（右向き正）',sol[A]),
                 ('3','u',_us), ('4','X',_Xs), ('5','高さ',_h5), ('5','t_1',_t1)], vals=_v)
# (3) 記述欄の式
for _d in _v:
    assert abs(float((_z[_p].subs(_u,_us)-(V0+M*_us/(M+m))).subs(_d)))<1e-9 and abs(float((_z[_q].subs(_u,_us)-(V0-m*_us/(M+m))).subs(_d)))<1e-9
# 運動方程式の数値積分とも比べる（斜面・水平面・ばね）
_f=lambda q: float(q.subs(vals))
assert abs(np.sqrt(2*Ecm/mu)/_f(_us)-1)<1e-7 and abs(ss.y[0].max()/_f(_Xs)-1)<1e-4
assert abs((2*tsn+2*Dv/_f(_us)+ss.t_events[0][0])/_f(_t1)-1)<1e-7
# (5) 移動距離 V0 t1：Q の変位＝V0×時間−m/(M+m)×（P の相対変位）．相対変位は往復で 0 になる
assert abs(X-(V0v*tsn-mv/(Mv+mv)*L*np.cos(tv)))<1e-7
