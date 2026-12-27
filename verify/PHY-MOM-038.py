# S0110-1: launch on rough floor, non-bouncing landing with friction impulse, slide; maximize total distance
import sympy as sp, numpy as np
v,g,mu,th = sp.symbols('v g mu theta', positive=True)
u = v*(sp.cos(th)-mu*sp.sin(th))       # horizontal speed after landing (if >=0)
X = v**2*sp.sin(2*th)/g + u**2/(2*mu*g)
X2 = sp.simplify(sp.expand_trig(X))
print('X(theta) =', sp.simplify(sp.trigsimp(X)))
# stationary point
d = sp.simplify(sp.diff(X,th))
print('dX/dtheta at tan(theta)=mu :', sp.simplify(d.subs(th, sp.atan(mu))))
print('X at tan(theta)=mu:', sp.simplify(X.subs(th, sp.atan(mu))))
# alternative derivation: rewrite in 2theta
a = sp.symbols('a')
Xa = v**2/g*(sp.sin(a)/2 + sp.cos(a)*(1-mu**2)/(4*mu) + (1+mu**2)/(4*mu))
print('check identity:', sp.simplify(Xa.subs(a,2*th) - X))
# numeric brute force over theta, piecewise
def Xn(t,muv,vv=1.0,gv=1.0):
    uu = vv*(np.cos(t)-muv*np.sin(t))
    return vv**2*np.sin(2*t)/gv + (uu**2/(2*muv*gv) if uu>0 else 0.0)
ths=np.linspace(0,np.pi/2,200001)
for muv in [0.1,0.3,0.5,0.8,1.0,1.5,3.0]:
    uu=np.clip(np.cos(ths)-muv*np.sin(ths),0,None); vals=np.sin(2*ths)+uu**2/(2*muv); i=vals.argmax()
    pred = (1+muv**2)/(2*muv) if muv<1 else 1.0
    pth = np.degrees(np.arctan(muv)) if muv<1 else 45.0
    print(f'mu={muv}: numeric max {vals[i]:.6f} at {np.degrees(ths[i]):.3f} deg ; predicted {pred:.6f} at {pth:.3f} deg')
# impulse-level check: simulate collision with large normal force profile (e=0) and coulomb friction
def collide(theta,muv,vv=1.0):
    vx,vy=vv*np.cos(theta),-vv*np.sin(theta)  # landing velocity
    dt=1e-4; K=1e2  # N(t)=K*(-vy): damper contact, no rebound; gravity neglected during contact
    while vy<-1e-10:
        N=K*(-vy)
        vy+= N*dt
        if vx>0:
            vx=max(vx-muv*N*dt,0.0)
    return vx
for th_deg,muv in [(20,0.3),(40,0.5),(60,0.8),(30,2.0)]:
    t=np.radians(th_deg); print('collision sim',th_deg,muv,collide(t,muv),' formula',max(np.cos(t)-muv*np.sin(t),0))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_J,_T,_t=sp.symbols('_J _T _t',positive=True)
_Jn=sp.solve(sp.Eq(-v*sp.sin(th)+_J,0),_J)[0]; _u=v*sp.cos(th)-mu*_Jn           # 単位質量あたりの力積
_tf=sp.solve(sp.Eq(v*sp.sin(th)*_t-g*_t**2/2,0),_t)[0]; _R=v*sp.cos(th)*_tf      # 落下点まで
_X=_R+_u**2/(2*mu*g)
_XT=sp.simplify(sp.expand(_X/sp.cos(th)**2).subs(sp.sin(th),_T*sp.cos(th)))/(1+_T**2)   # tanθ=T で表す
_ts=sp.solve(sp.numer(sp.together(sp.diff(_XT,_T))),_T); assert len(_ts)==1
_a4=[q for q in sp.solve(sp.Eq(sp.diff(sp.sin(2*th),th),0),th) if 0<q<sp.pi/2]; assert len(_a4)==1
check(__file__, [('1',1,_u), ('2',1,_X), ('2',2,_R), ('3',1,_ts[0]), ('3','X の最大値',_XT.subs(_T,_ts[0])), ('4','θ',_a4[0]), ('4','X の最大値',_R.subs(th,_a4[0]))],
      vals=[{v:7.3,g:9.8,mu:.37,th:.62}, {v:4.1,g:9.8,mu:.71,th:.85}])
# 数値：θ の総当たり（v=g=1）と、衝突の細かい計算
for muv in [.1,.3,.5,.8,1.,1.5,3.]:
    _uu=np.clip(np.cos(ths)-muv*np.sin(ths),0,None); _y=np.sin(2*ths)+_uu**2/(2*muv); _i=_y.argmax()
    _n={mu:muv,v:1,g:1}; _best=(_ts[0],_XT.subs(_T,_ts[0])) if muv<1 else (sp.tan(_a4[0]),_R.subs(th,_a4[0]))
    assert _ok(_y[_i],_best[1].subs(_n),1e-8) and _ok(np.tan(ths[_i]),_best[0].subs(_n),1e-3)
for _d,muv in [(20,.3),(40,.5),(60,.8),(30,2.)]:
    _q=np.radians(_d); assert abs(collide(_q,muv)-max(float(_u.subs({v:1,mu:muv,th:_q})),0))<1e-4
