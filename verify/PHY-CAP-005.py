# N20-1: charged isolated plate M between L (x=-a) and N (x=+a); L grounded, N at potential V0 (V0=0 for parts 1-4)
import sympy as sp, numpy as np
a,x,q,V0,C0,k,m,v=sp.symbols('a x q V0 C0 k m v',real=True)
eS=C0*a                          # eps*S
C1=eS/(a+x); C2=eS/(a-x)
VM=sp.symbols('VM')
VMs=sp.solve(sp.Eq(C1*(VM-0)+C2*(VM-V0),q),VM)[0]
QL=sp.simplify(C1*(0-VMs)); QN=sp.simplify(C2*(V0-VMs))
print('VM',sp.factor(VMs)); print('QL',sp.factor(QL)); print('QN',sp.factor(QN))
# current into N when M moves at v (dx/dt=v)
print('dQN/dx', sp.simplify(sp.diff(QN,x)))
# force on M (+x): faces: right face field E_R=(VM-V0)/(a-x), left face E_L=VM/(a+x); pressure eps E^2/2 outward
ER=(VMs-V0)/(a-x); EL=VMs/(a+x)
F=sp.simplify(eS/2*(ER**2-EL**2)/1)  # eps*S/2 * E^2 , eps S = eS (S cancels: eps*E^2/2 * S)
print('F',sp.expand(sp.simplify(F)))
# energy-method check (V0=0): U = q^2/(2(C1+C2)), F=-dU/dx
U=q**2/(2*(C1+C2)); print('F energy (V0=0)', sp.simplify(-sp.diff(U,x)), ' vs ', sp.simplify(F.subs(V0,0)))
# energy-method with battery: Fx = -d/dx[ q^2/(2(C1+C2)) ... ] -- use generalized: F = -dU/dx|_q + V0 dQN/dx ... check
Ue=sp.Rational(1,2)*(C1*VMs**2+C2*(V0-VMs)**2)
Fe=sp.simplify(-sp.diff(Ue,x)+V0*sp.diff(QN,x))
print('F energy w/ battery minus F', sp.simplify(Fe-F))
# numeric oscillation check: m=1,k=3,q=1,a=1,C0=1 -> keff = k - q^2/(2a^2C0)=2.5
from scipy.integrate import solve_ivp
Ff=sp.lambdify((x,),F.subs({q:1,a:1,C0:1,V0:0}))
f=lambda t,y:[y[1],-3*y[0]+Ff(y[0])]
s=solve_ivp(f,[0,30],[1e-3,0],max_step=1e-3,rtol=1e-11,atol=1e-14)
yy=s.y[0]; idx=np.where((yy[:-1]<0)&(yy[1:]>=0))[0]; T=np.mean(np.diff(s.t[idx]))
print('omega num',2*np.pi/T,'theory',np.sqrt(2.5))

# 登録した答えとの照合（L、M、N の3枚の帯電した面の重ね合わせで解き直す）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
_l,_n=sp.symbols('Q_L Q_N',real=True)
_e1=(_l-q-_n)/(2*eS); _e2=(_l+q-_n)/(2*eS)                 # LM 間、MN 間の電場（+x 向き正）
_s=sp.solve([_l+q+_n, -_e1*(a+x)-_e2*(a-x)-V0],[_l,_n],dict=True)[0]   # 外側の電場 0、N の電位 V0（L は接地で 0）
_vm=sp.simplify((-_e1*(a+x)).subs(_s)); _qn=sp.simplify(_n.subs(_s)); _F=sp.simplify((q*(_l-_n)/(2*eS)).subs(_s))   # M は L と N の電荷から力を受ける
_z={V0:0}
_sets=[{a:1.3,x:.47,q:.83,V0:.71,C0:.57,k:1.9,m:.64,v:.29},{a:.7,x:-.31,q:1.4,V0:.45,C0:2.1,k:3.7,m:1.8,v:-1.6}]
check(__file__, [('1','Q_N',_qn.subs(_z)),('2','I',sp.diff(_qn.subs(_z),x)*v)], vals=_sets)       # G を L→N に流れる電流＝N の電気量の増える割合
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
def _osc(s,V,x0,sgn=1):                                     # m x''=−kx+F の数値積分：角振動数、電流の最大値、エネルギー（電池の仕事 V·ΔQ_N を引く）の変動
    p={**s,V0:V}; p.pop(x); p.pop(v)
    Fn=sp.lambdify(x,_F.subs(p)); Qn=sp.lambdify(x,_qn.subs(p)); Un=sp.lambdify(x,((V0*_qn+q*_vm)/2-V0*_qn).subs(p))
    xe=[]; g=np.linspace(-s[a],s[a],4002)[1:-1]; h=lambda X:-s[k]*X+Fn(X)
    for A,B in zip(g,g[1:]):
        if h(A)*h(B)<0: xe.append(brentq(h,A,B,xtol=1e-14))
    assert len(xe)==1                                       # つり合いの位置は −a<x<a に1つだけ
    X0=xe[0]; ev=lambda t,y:y[0]-X0; ev.direction=1
    r=solve_ivp(lambda t,y:[y[1],h(y[0])/s[m]],[0,40],[X0+x0,0],rtol=1e-11,atol=1e-13,events=ev,dense_output=True)
    y=r.sol(np.linspace(0,40,40001)); dt=1e-3; I=np.diff([Qn(X) for X in y[0]])/dt
    En=s[m]*y[1]**2/2+s[k]*y[0]**2/2+np.array([Un(X) for X in y[0]])
    assert np.ptp(En)<1e-7
    return X0,2*np.pi/np.mean(np.diff(r.t_events[0])),np.max(np.abs(I))
_num=0
for _p in _sets:
    _A=.21*_p[a]; _g=lambda w,**e: float(sp.sympify(w).subs(_p))
    _x0,_w0,_I0=_osc(_p,0,_A); _x1,_w1,_=_osc(_p,_p[V0],.03*_p[a])
    _kc=float(sp.diff(_F.subs(_z),x).subs(_p))              # 復元力の符号が変わる k（M は x 方向だけに動ける）
    for _kk,_st in ((_kc*.999,False),(_kc*1.001,True)):
        for _d in np.linspace(-.99,.99,40)*_p[a]: assert ((-_kk*_d+float(_F.subs({**_p,V0:0,x:_d})))*_d<0)==_st
    _w=sp.sqrt((k-q**2/(2*a**2*C0))/m)
    _tex=[('1 V_M',_g(_vm.subs(_z)),q*(a**2-x**2)/(2*a**2*C0),1e-6),('3 F',_g(_F.subs(_z)),q**2*x/(2*a**2*C0),1e-6),
          ('4 k の下限',_kc,q**2/(2*a**2*C0),1e-6),('4 ω',_w0,_w,1e-6),('4 電流の最大値',_I0,q*_w*_A/(2*a),1e-5),
          ('5 x_e',_x1,-a*C0*q*V0/(2*a**2*C0*k-q**2),1e-6),('5 ω',_w1,_w,1e-6)]
    for _m,_c,_f,_t in _tex: assert _ok(_c,_g(_f),_t), _m   # 名前、計算、答え、ずれの範囲
    assert abs(_x0)<1e-9 and _x1<0
print('PHY-CAP-005：記述の式',len(_tex),'個と一致')
