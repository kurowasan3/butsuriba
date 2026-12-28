# N34-1: fixed wires P(-a,0),Q(a,0) current I (into page); movable wire W on x=0 (vertical guide), current I' out of page, lambda per length.
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
mu,I,Ip,a,y,lam,g=sp.symbols('mu0 I Ip a y lambda g',positive=True)
# force per length via vector Biot-Savart: field of line current I*zhat at point r: mu I/(2pi) zhat x rhat / |r|
def Bfield(Icur,x0,y0,x,yy):
    dx,dy=x-x0,yy-y0; r2=dx**2+dy**2
    return sp.Matrix([-dy,dx,0])*mu*Icur/(2*sp.pi*r2)
Btot=Bfield(-I,-a,0,0,y)+Bfield(-I,a,0,0,y)   # into page = -z
F=sp.Matrix([0,0,Ip]).cross(Btot)            # per length, current +z (out of page)
F=sp.simplify(F); print('F per length =',F.T)
Fy=F[1]
ymax=sp.solve(sp.diff(Fy,y),y); print('max at',ymax, ' Fmax=',sp.simplify(Fy.subs(y,a)))
Ipmin=sp.solve(sp.Eq(Fy.subs(y,a),lam*g),Ip)[0]; print('Ip_min=',Ipmin)
sols=sp.solve(sp.Eq(Fy.subs(Ip,sp.Rational(5,4)*Ipmin),lam*g),y); print('equilibria at Ip=5/4 Ipmin:',sols)
dF=sp.diff(Fy,y).subs(Ip,sp.Rational(5,4)*Ipmin)
for s in sols: print(' y=',s,' dF/dy=',sp.simplify(dF.subs(y,s)))
w2=sp.simplify(-dF.subs(y,2*a)/lam); print('omega^2=',w2,' T=',sp.simplify(2*sp.pi/sp.sqrt(w2)))
# numeric ODE: small oscillation period at y=2a and instability at a/2
an,gn=0.05,9.8
f=sp.lambdify(y,(Fy.subs(Ip,sp.Rational(5,4)*Ipmin)/lam).subs({a:an,g:gn}))
s1=solve_ivp(lambda t,u:[u[1],f(u[0])-gn],[0,2],[2*an*1.001,0],max_step=1e-4,dense_output=True)
yy=s1.y[0]; tt=s1.t; idx=[i for i in range(1,len(yy)-1) if yy[i]>yy[i-1] and yy[i]>=yy[i+1]]
print('numeric period',np.diff(tt[idx]).mean(),' formula',float(2*np.pi*np.sqrt(10*an/(3*gn))))
s2=solve_ivp(lambda t,u:[u[1],f(u[0])-gn],[0,0.5],[an/2*1.001,0],max_step=1e-4)
print('start a/2*1.001 -> y after 0.5s /a =',s2.y[0,-1]/an)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
_ip=sp.Symbol("I'",positive=True)
_vals=[{mu:1.3,I:2.1,_ip:.8,a:.37,y:.59,lam:1.7,g:9.8}, {mu:.6,I:.9,_ip:3.4,a:1.9,y:.45,lam:.23,g:9.8}]
assert sp.simplify(F[0])==0 and F[2]==0 and all(float(Fy.subs(Ip,_ip).subs(_s))>0 for _s in _vals)      # (1) 合力は +y（鉛直上向き）だけ
_smax=sp.solve(sp.diff(Fy,y),y); assert len(_smax)==1
_Imin=sp.solve(sp.Eq(Fy.subs(y,_smax[0]),lam*g),Ip)[0]
check(__file__, [('1','合力の大きさ',Fy.subs(Ip,_ip)), ('2',"I'_0",_Imin), ('3','y',sols), ('5','周期',2*sp.pi/sp.sqrt(w2))], vals=_vals)
_ys=np.geomspace(1e-4,1e4,200001)                             # 高さの走査（a を単位にとる）
for _s in _vals:
    _h=lambda c: sp.lambdify(y,(Fy.subs(Ip,c*_Imin)/(lam*g)).subs({k:v for k,v in _s.items() if k!=y}))(_ys*_s[a])-1      # 磁気力/重力−1
    _n=lambda c: [_ys[i] for i in np.nonzero(np.diff(np.sign(_h(c))))[0]]
    assert len(_n(.999))==0 and len(_n(1.001))==2             # (2) I'_0 を境に、静止できる高さが現れる
    assert np.allclose(_n(1.25),[.5,2],rtol=2e-4)             # (3) ほかに解は無い
# (4) y=a/2 から上へずらすと上がり続け、折り返すのは y=2a を越えた先（エネルギー保存の点）。y=2a からは近くで振動する
_s0=.5*1.001; _top=brentq(lambda u: 1.25*np.log((1+u*u)/(1+_s0**2))-(u-_s0),2.01,10)
_g=lambda u0,T: solve_ivp(lambda t,u:[u[1],f(u[0])-gn],[0,T],[u0*an,0],rtol=1e-11,atol=1e-13,max_step=2e-3).y/an
_u=_g(_s0,3); _k=int(np.argmax(_u[0])); print('a/2 から放したときの最高点 y/a =',_top)
assert np.all(np.diff(_u[0][:_k+1])>0) and abs(_u[0][_k]-_top)<1e-3 and abs(_u[0].min()-_s0)<1e-9
for _d in (.001,-.001): _w=_g(2+_d,3)[0]; assert abs(np.abs(_w-2).max()-.001)<2e-6 and (_w-2).min()<-.0009 and (_w-2).max()>.0009
assert abs(np.diff(tt[idx]).mean()-float(2*sp.pi/sp.sqrt(w2.subs({a:an,g:gn}))))<1e-3*.82       # (5) 数値積分の周期
