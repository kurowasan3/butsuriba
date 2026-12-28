# K20232-1: hemispherical analyzer as Kepler problem
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
a,b,V0,e,m,r,r0,K0,dl,s=sp.symbols('a b V0 e m r r0 K0 delta s',positive=True)
# field between concentric spheres with potential difference V0: E = V0*a*b/((b-a) r^2)
Q=sp.symbols('Q',positive=True); k=sp.symbols('k',positive=True)
Vdiff=k*Q/a-k*Q/b
Qs=sp.solve(sp.Eq(Vdiff,V0),Q)[0]
E=sp.simplify(k*Qs/r**2); print('E=',E)
kap=e*V0*a*b/(b-a)     # force = kap/r^2
K0s=sp.simplify(kap/(2*r0)); print('K0=',K0s)
# exit radius for K=K0(1+delta), perpendicular entry
r1=sp.symbols('r1',positive=True)
v=sp.sqrt(2*K0s*(1+dl)/m); v1=v*r0/r1
eq=sp.Eq(m*v**2/2-kap/r0, m*v1**2/2-kap/r1)
sols=sp.solve(eq,r1); print('r1 sols',[sp.simplify(x) for x in sols])
# window for slit half-width w/2 = s*r0
d1=sp.solve(sp.Eq((1+dl)/(1-dl),1+s),dl); d2=sp.solve(sp.Eq((1+dl)/(1-dl),1-s),dl)
print('delta+',d1,' delta-',d2, ' width',sp.simplify(d1[0]-d2[0]))
# numeric orbit check
an,bn,r0n=1.0,1.6,1.3; kapn=1.0; mn=1.0
K0n=kapn/(2*r0n)
for dd in [0.05,-0.05,0.1]:
    vn=np.sqrt(2*K0n*(1+dd)/mn)
    def rhs(t,y):
        x,yy,vx,vy=y; rr=np.hypot(x,yy); A=-kapn/mn/rr**3
        return [vx,vy,A*x,A*yy]
    ev=lambda t,y: y[1]; ev.terminal=True; ev.direction=-1  # cross y=0 going to negative? start at (-r0,0) moving +y
    sol=solve_ivp(rhs,[0,100],[-r0n,0,0,vn],events=ev,rtol=1e-12,atol=1e-12)
    # start at X=(-r0,0) moving +y, clockwise around to Y on +x axis
    ye=sol.y_events[0][0]
    print(dd,'numeric exit r',ye[0],' theory',r0n*(1+dd)/(1-dd), ' max r', np.max(np.hypot(sol.y[0],sol.y[1])))
# photoemission numeric example: thresholds

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_val=lambda x,s: float(x(s) if callable(x) and not hasattr(x,'subs') else sp.sympify(x).subs(s))   # 式か関数を、値の組 s で数にする
from scipy.optimize import brentq
_v,_G=sp.symbols('v_ G',positive=True)
_E=sp.solve(sp.Eq(sp.integrate(_G/r**2,(r,a,b)),V0),_G)[0]/r**2       # E=G/r^2 を a から b まで足すと V0
_K0=(m*_v**2/2).subs(_v,sp.solve(sp.Eq(m*_v**2/r0,e*_E.subs(r,r0)),_v)[0])   # 円運動の式
_pot=lambda R: -sp.integrate(e*_E,(r,R,sp.oo)); _K=_K0*(1+dl)
_r1=[x for x in sp.solve(sp.Eq(_K*(1-r0**2/r1**2),_pot(r1)-_pot(r0)),r1) if sp.simplify(x-r0)!=0]; assert len(_r1)==1
w=sp.symbols('w',positive=True)
_dk=[sp.solve(sp.Eq(_r1[0],r0+sg*w/2),dl)[0] for sg in (1,-1)]
_DK=K0*w*sp.limit(sp.simplify((_dk[0]-_dk[1])/w),w,0)                 # 通れる範囲の幅の、w の1次の係数
_S=[{a:1.1,b:2.3,V0:3.1,e:.8,m:1.4,r:1.9,r0:1.6,K0:2.7,dl:.13,w:.021,'h':.7,'nu':9.1,'W_t':1.3,'eps_t':.9},
    {a:.6,b:1.7,V0:1.9,e:1.3,m:.5,r:.8,r0:.9,K0:1.2,dl:-.17,w:.013,'h':1.9,'nu':4.3,'W_t':2.2,'eps_t':1.7}]
def _orb(s,d_):          # 運動方程式の数値積分。直線 PX に戻る点での距離・動径方向の速度と、途中の r の最小・最大
    c=float((e*_E*r**2).subs(s))/s[m]; R=s[r0]; u=np.sqrt(c/R*(1+d_))
    f=lambda tt,y_:[y_[2],y_[3],-c*y_[0]/np.hypot(y_[0],y_[1])**3,-c*y_[1]/np.hypot(y_[0],y_[1])**3]
    ev=lambda tt,y_:y_[1]; ev.terminal=True; ev.direction=-1
    o=solve_ivp(f,[0,1e4],[-R,0,0,u],events=ev,rtol=1e-10,atol=1e-12); z=o.y_events[0][0]; rr=np.hypot(o.y[0],o.y[1])
    assert z[0]>0
    return z[0],z[2]/np.hypot(z[2],z[3]),rr.min(),rr.max()
for _s in _S:                                                          # 光電子の側から、検出される V0 の両端を作る
    _KV=sp.lambdify(V0,_K0.subs({k_:x for k_,x in _s.items() if k_ is not V0 and hasattr(k_,'name')}))
    _top=_s['h']*_s['nu']-_s['W_t']                                    # E_i=E_M の電子の運動エネルギー
    assert _top-_s['eps_t']>0
    _Ks=_top-np.linspace(0,_s['eps_t'],101); _Vs=[brentq(lambda V:_KV(V)-k_,1e-6,1e3,xtol=1e-13) for k_ in _Ks]
    _s['V_1'],_s['V_2']=min(_Vs),max(_Vs)
check(__file__, [('1','E(r)',_E), ('1','K_0',_K0), ('2','r_1',_r1[0]), ('4','ΔK',_DK), ('5','W',lambda s:s['W_t']), ('5','ε',lambda s:s['eps_t'])],
      vals=_S)
def _edge(s,lim):   # 途中で電極に届き始める δ を、軌道の数値積分の二分法で
    ok=lambda d_: (lambda o: s[a]<o[2] and o[3]<s[b])(_orb(s,d_))
    assert ok(0) and not ok(lim)
    x,y_=0.,lim
    for _ in range(26): z=(x+y_)/2; x,y_=(z,y_) if ok(z) else (x,z)
    return x
_tex=[('3 下限',lambda s:_edge(s,-.8),-(r0-a)/(r0+a),_S), ('3 上限',lambda s:_edge(s,.8),(b-r0)/(b+r0),_S)]
for _n,_c,_f,_vs in _tex:
    for _s in _vs: assert abs(_val(_c,_s)-_val(_f,_s))<=1e-6*abs(_val(_f,_s)), _n
for _s in _S:
    for _d in (-.6,-.2,.2,.6):                                         # 角 π 回った点で速度は PX に垂直。途中の r は両端の間
        _o=_orb(_s,_d); assert abs(_o[0]-_s[r0]*(1+_d)/(1-_d))<1e-6*_o[0] and abs(_o[1])<1e-6
        assert abs(_o[2]-min(_s[r0],_o[0]))<1e-6 and abs(_o[3]-max(_s[r0],_o[0]))<1e-6
    _lo,_hi=[_val(x[2],_s) for x in _tex]                              # δ を走査して、当たらない範囲が1つながりで抜けが無い
    for _d in np.linspace(-.85,.85,60): _o=_orb(_s,_d); assert (_s[a]<_o[2] and _o[3]<_s[b])==(_lo<_d<_hi), _d
    _ex=_val((_dk[0]-_dk[1])*K0,_s); assert abs(_ex/_val(_DK,_s)-1)<(_s[w]/_s[r0])**2     # 近似しない幅とのずれは2次以下
print('PHY-ESF-009：記述欄の式',len(_tex),'個と一致')
