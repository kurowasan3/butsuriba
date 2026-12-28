# J099-1: +Q at O, -4Q at (-a,0). Field-zero point, axial vs transverse stiffness (Earnshaw), periods, escape speed
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
k,Q,q,a,m,x,y=sp.symbols('k Q q a m x y',positive=True)
V=k*Q/sp.sqrt(x**2+y**2)-4*k*Q/sp.sqrt((x+a)**2+y**2)
Ex=-sp.diff(V,x); Ey=-sp.diff(V,y)
print('zeros on axis:',sp.solve(sp.Eq(Ex.subs(y,0).subs(x,x),0),x))
Vxx=sp.simplify(sp.diff(V,x,2).subs({y:0,x:a})); Vyy=sp.simplify(sp.diff(V,y,2).subs({y:0,x:a}))
print('V_xx(a)=',Vxx,' V_yy(a)=',Vyy,' sum*:',sp.simplify(Vxx+2*Vyy))
kpar=q*Vxx; kperp=q*Vyy
print('k_par for +q:',kpar,' k_perp for +q:',kperp)
print('T1 =',sp.simplify(2*sp.pi*sp.sqrt(m/kpar)))
print('for -q: k_perp=',-q*Vyy,' T2=',sp.simplify(2*sp.pi*sp.sqrt(m/(-q*Vyy))))
# transverse force at (a,y) to 1st order
Fy=sp.series((q*Ey).subs(x,a),y,0,2).removeO(); print('F_y(a,y) ~',sp.simplify(Fy))
Fx=sp.series((q*Ex).subs(x,a),y,0,2).removeO(); print('F_x(a,y) ~',sp.simplify(Fx))
Va=sp.simplify(V.subs({y:0,x:a})); print('V(a)=',Va,' escape v=',sp.sqrt(2*q*(0-Va)/m))
# check V monotonic increasing for x>a toward 0
print('V(x) on axis x>a derivative at 2a:',sp.simplify(sp.diff(V.subs(y,0),x).subs(x,2*a)))
# numeric: tube along x, small oscillation period
kv,Qv,qv,av,mv=1.0,1.0,1.0,1.0,1.0
def rhs(t,s):
    X=s[0]; F=qv*kv*Qv*(1/X**2-4/(X+av)**2); return [s[1],F/mv]
sol=solve_ivp(rhs,[0,30],[1.001,0],rtol=1e-11,atol=1e-13,dense_output=True,max_step=0.01)
xs=sol.y[0]; ts=sol.t
up=[ts[i] for i in range(1,len(xs)) if xs[i-1]<1 and xs[i]>=1]
print('num T1',np.diff(up).mean(),' formula',2*np.pi)
# negative charge in tube along y at x=a
def rhs2(t,s):
    Y=s[0]; F=-qv*kv*Qv*(Y/(av**2+Y**2)**1.5-4*Y/((2*av)**2+Y**2)**1.5); return [s[1],F/mv]
sol2=solve_ivp(rhs2,[0,40],[0.001,0],rtol=1e-11,atol=1e-14,max_step=0.01)
ys=sol2.y[0]; ts=sol2.t
up=[ts[i] for i in range(1,len(ys)) if ys[i-1]<0 and ys[i]>=0]
print('num T2',np.diff(up).mean(),' formula',2*np.pi*np.sqrt(2))
# free +q released at (a,1e-4): diverges?
def rhs3(t,s):
    X,Y=s[0],s[1]; r1=(X**2+Y**2)**1.5; r2=((X+av)**2+Y**2)**1.5
    Fx=kv*Qv*qv*(X/r1-4*(X+av)/r2); Fy=kv*Qv*qv*(Y/r1-4*Y/r2); return [s[2],s[3],Fx,Fy]
sol3=solve_ivp(rhs3,[0,6],[1,1e-4,0,0],rtol=1e-11,atol=1e-14)
print('free +q y(t) at t=0,2,4,6:',[float(np.interp(tt,sol3.t,sol3.y[1])) for tt in (0,2,4,6)], ' expected growth exp(t/sqrt2)')
print('cosh(6/sqrt2)*1e-4=',1e-4*np.cosh(6/np.sqrt(2)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_val=lambda x,s: float(x(s) if callable(x) and not hasattr(x,'subs') else sp.sympify(x).subs(s))   # 式か関数を、値の組 s で数にする
from scipy.optimize import brentq
from scipy.integrate import quad
_S=[{k:1.3,Q:.8,q:.6,a:1.7,m:2.1,y:.013}, {k:.9,Q:2.2,q:1.4,a:.55,m:.37,y:-.004}]
def _F(s,X,Y,sg=1):      # 小球（電気量 sg*q）が受ける力。2つの点電荷のクーロン力の和
    r1,r2=np.hypot(X,Y),np.hypot(X+s[a],Y); c=sg*s[k]*s[Q]*s[q]
    return c*np.array([X/r1**3-4*(X+s[a])/r2**3, Y/r1**3-4*Y/r2**3])
def _zero(s):            # x 軸の全体を走査。電荷の位置をまたぐ区間は除く
    out=[]
    for lo,hi in ((-60,-1),(-1,0),(0,60)):
        g=s[a]*(np.linspace(lo,hi,20001)[1:-1]); f=_F(s,g,0*g)[0]
        out+=[brentq(lambda X:_F(s,X,0.)[0],g[i],g[i+1],xtol=1e-14) for i in np.nonzero(f[:-1]*f[1:]<0)[0]]
    assert len(out)==1; return out[0]
def _Tn(s,ax,sg):        # 管の中の微小振動の周期（運動方程式の数値積分）
    A=1e-4*s[a]; P=_zero(s); f=(lambda z:_F(s,P+z,0.,sg)[0]) if ax==0 else (lambda z:_F(s,P,z,sg)[1])
    ev=lambda tt,z:z[0]; ev.direction=1
    o=solve_ivp(lambda tt,z:[z[1],f(z[0])/s[m]],[0,40*np.sqrt(s[m]*s[a]**3/(s[k]*s[Q]*s[q]))],[A,0],events=ev,rtol=1e-10,atol=1e-14)
    return np.diff(o.t_events[0]).mean()
_h=1e-6
_Fy=lambda s: s[y]*(_F(s,_zero(s),_h*s[a])[1]/(_h*s[a]))                # y の1次の係数×y
_vm=lambda s: np.sqrt(2/s[m]*quad(lambda u:-_F(s,_zero(s)/u,0.)[0]*_zero(s)/u**2,1e-9,1,epsrel=1e-10)[0])   # 無限遠までに力に逆らってする仕事
check(__file__, [('1','Pの座標',[_zero,0]), ('2','T_1',lambda s:_Tn(s,0,1)), ('3','F_y',_Fy), ('4','T_2',lambda s:_Tn(s,1,-1)),
                 ('4','T_2/T_1',lambda s:_Tn(s,1,-1)/_Tn(s,0,1)), ('5','vの最小値',_vm)], vals=_S, tol=1e-6)
for _s in _S:
    _P,_e=_zero(_s),1e-4*_s[a]
    for _z in (_e,-_e):                                               # 向きごとの安定・不安定（+q と −q）
        assert _F(_s,_P+_z,0.)[0]*_z<0 and _F(_s,_P,_z)[1]*_z>0       # +q：x に安定、y に不安定
        assert _F(_s,_P+_z,0.,-1)[0]*_z>0 and _F(_s,_P,_z,-1)[1]*_z<0 # −q：x に不安定、y に安定
        _ev=lambda tt,z:abs(z[0]-_P)-.3*_s[a]; _ev.terminal=True      # 管なしの −q は、x の正負どちらにずらしても離れていく
        _o=solve_ivp(lambda tt,z:[z[2],z[3],*(_F(_s,z[0],z[1],-1)/_s[m])],[0,1e4],[_P+_z,0,0,0],events=_ev,rtol=1e-9,atol=1e-12)
        assert _o.t_events[0].size==1 and (_o.y[0,-1]-_P)*_z>0
    _g=np.geomspace(_P*1.0001,1e5*_P,4000); assert np.all(_F(_s,_g,0*_g)[0]<0)      # x>a で力はずっと −x 向き
    for _c in (.99,1.01):                                             # 最小の速さの前後で、引き返すか遠ざかり続けるか
        _ev=lambda tt,z:z[1]; _ev.terminal=True; _far=lambda tt,z:z[0]-1e4*_P; _far.terminal=True
        _o=solve_ivp(lambda tt,z:[z[1],_F(_s,z[0],0.)[0]/_s[m]],[0,1e9],[_P,_c*_vm(_s)],events=[_ev,_far],rtol=1e-9,atol=1e-12)
        assert (_o.t_events[0].size==1)==(_c<1) and (_o.t_events[1].size==1)==(_c>1)
print('PHY-ESF-010：安定性・脱出の判定も一致')
