# S0402-1: aberration-free refracting surfaces from equal optical path (ellipse e=1/n, hyperbola e=n)
import sympy as sp, numpy as np
from scipy.optimize import brentq
n,f,g,x,y,r,th=sp.symbols('n f g x y r theta',positive=True)
# (1) ellipse: parallel light in air (n=1) along +x, vertex O at origin, focus F=(f,0) in glass
E=sp.expand(n**2*((f-x)**2+y**2)-(n*f-x)**2)
a=n*f/(n+1); b2=(n-1)*f**2/(n+1)
canon=sp.expand((n**2-1)*((x-a)**2/a**2+y**2/b2-1)*a**2)
print('(1) ellipse proportional?', sp.simplify(E-canon))
e=sp.sqrt(1-b2/a**2); print('    e=',sp.simplify(e),' focus at', sp.simplify(a+a*e))
# (2) vertex radius
R=sp.simplify(b2/a); print('(2) R_vertex=',R,'  paraxial n/f=(n-1)/R ->',sp.simplify(n/f-(n-1)/R))
# brute-force ray trace: refract parallel ray at height y0 on ellipse, check passes through F
nn,ff=1.5,1.0
an=nn*ff/(nn+1); bn=np.sqrt((nn-1)/(nn+1))*ff
for y0 in [0.05,0.2,0.35,0.44]:
    xs=an-an*np.sqrt(1-y0**2/bn**2)
    N=np.array([(xs-an)/an**2, y0/bn**2]); N/=np.linalg.norm(N)   # outward normal (toward air, -x side)
    d=np.array([1.0,0]); cosi=-d@N
    k=1/nn; cost=np.sqrt(1-k**2*(1-cosi**2)); t=k*d+(k*cosi-cost)*N
    # distance from F to line
    P=np.array([xs,y0]); F=np.array([ff,0]); q=F-P; dist=abs(t[0]*q[1]-t[1]*q[0])
    print('    ray y0=%.2f miss distance %.2e'%(y0,dist))
# (3) hyperbola: point source F at origin in air, vertex at x=g, glass x>surface, rays become parallel to x
H=sp.Eq(sp.sqrt(x**2+y**2), n*x-(n-1)*g)
rpol=sp.solve(sp.Eq(r, n*r*sp.cos(th)-(n-1)*g),r)[0]; print('(3) r(theta)=',sp.simplify(rpol))
# conic check: x^2+y^2=(n x-(n-1)g)^2 -> (n^2-1)x^2 -... ; eccentricity
Q=sp.expand((n*x-(n-1)*g)**2-x**2-y**2)
print('    conic coeffs x^2:',Q.coeff(x,2),' y^2:',Q.coeff(y,2),'-> hyperbola (opposite signs)')
# focal-directrix form r = n (x - d) with d=(n-1)g/n => e=n
# (4) theta_max
print('(4) cos theta_max = 1/n ; n=1.5 ->', np.degrees(np.arccos(1/1.5)))
# brute-force ray trace for hyperbola
gn=1.0
for thv in np.radians([5,20,40,47]):
    rr=(nn-1)*gn/(nn*np.cos(thv)-1); P=rr*np.array([np.cos(thv),np.sin(thv)])
    # surface F(x,y)= sqrt(x^2+y^2) - n x + (n-1)g =0 ; gradient
    G=np.array([P[0]/rr-nn, P[1]/rr]); N=G/np.linalg.norm(G)   # points toward air? check sign
    if N@P>0: N=-N
    d=P/rr; cosi=-d@N
    k=1/nn; cost=np.sqrt(1-k**2*(1-cosi**2)); t=k*d+(k*cosi-cost)*N
    print('    theta=%.0f deg refracted dir'%np.degrees(thv), np.round(t,10))
# (5) vertex radius of hyperbola: x=g+delta, expand
dl=sp.symbols('delta')
# paraxial: sqrt((g+d)^2+y^2) ~ g+d+y^2/(2g)  =>  g+d+y^2/(2g) = g+n d  => d = y^2/(2(n-1)g)
print('(5) delta =',sp.solve(sp.Eq(g+dl+y**2/(2*g), n*(g+dl)-(n-1)*g),dl))
# exact radius of curvature at vertex: y^2 = 2 R delta + ... ; implicit: Q=0 => R = -(Q_yy)/(Q_x) at vertex... compute
Qf=(n*x-(n-1)*g)**2-x**2-y**2
Rh=sp.simplify((-sp.diff(Qf,y,2)/sp.diff(Qf,x)).subs({x:g,y:0}))
print('    R_vertex hyperbola =',sp.simplify(sp.Abs(1/Rh)) , ' expect (n-1)g ; plano-convex f=R/(n-1) =', sp.simplify((n-1)*g/(n-1)))
# intermediate form used in the solution
lhs=(n+1)*(x-n*f/(n+1))**2+n**2/(n-1)*y**2-n**2*f**2/(n+1)
print('solution intermediate form check (0 expected):', sp.simplify(lhs*(n-1)-((n**2-1)*x**2-2*n*(n-1)*f*x+n**2*y**2)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_X,_Y=sp.symbols('X Y')
_E=sp.expand((n*f-x)**2-n**2*((f-x)**2+_Y))               # 等しい光学距離 x+n PF=nf を2乗（Y=y^2）
_xs=sorted(sp.solve(_E.subs(_Y,0),x,dict=False)+([0] if len(sp.solve(_E.subs(_Y,0),x))<2 else []),key=lambda q_:float(sp.sympify(q_).subs({n:1.5,f:1})))
assert len(_xs)==2                                      # 光軸との2つの交点
_yy=sp.solve(_E,_Y)[0]; _xm=sp.solve(sp.diff(_yy,x),x)[0]      # y^2 が最大の所＝中心
_ax,_ay=(_xs[1]-_xs[0])/2,sp.sqrt(_yy.subs(x,_xm))
_R1=sp.diff(_yy,x).subs(x,0)/2                            # 頂点で y^2=2Rx
_path=r+n*(_X-r*sp.cos(th))-(g+n*(_X-g))                   # F→P→平面 x=X の光学距離が、軸上の光と等しい
_rp=sp.solve(_path,r)[0]
_cm=sp.solve(sp.denom(sp.together(_rp)).subs(sp.cos(th),_X),_X)[0]      # r→∞ になる cosθ
_yh=sp.solve(sp.expand((g+n*(x-g))**2-x**2-_Y),_Y)[0]; _R2=sp.diff(_yh,x).subs(x,g)/2      # 双曲面の頂点で y^2=2R'(x-g)
_v38=[{n:1.53,f:.87,g:1.31,th:.41},{n:1.78,f:2.3,g:.47,th:.77}]
check(__file__, [('1','中心の x 座標',_xm), ('1','x 方向の半軸',_ax), ('1','y 方向の半軸',_ay), ('2','R',_R1), ('3','r',_rp),
      ('4','cos(θ_max)',_cm), ('4','θ_max',float('%.2g'%np.degrees(np.arccos(float(_cm.subs(n,1.5)))))), ('5',"R'",_R2)], vals=_v38)
def _refr(d_,N_,k_):                                      # ベクトルのスネルの法則（k=入射側/透過側の屈折率）
    N_=N_/np.linalg.norm(N_); N_=-N_ if N_@d_>0 else N_; c_=-d_@N_
    return k_*d_+(k_*c_-np.sqrt(1-k_**2*(1-c_**2)))*N_
for _s in _v38:
    _n,_f,_g=_s[n],_s[f],_s[g]; _c,_a,_b=[float(q_.subs(_s)) for q_ in (_xm,_ax,_ay)]
    assert abs(_c+np.sqrt(_a**2-_b**2)-_f)<1e-12 and abs(np.sqrt(_a**2-_b**2)/_a-1/_n)<1e-12      # F は楕円の焦点、離心率 1/n
    for _u in (.05,.4,.8,.97):                             # 楕円面：平行光が F を通る／光学距離は元の式（2乗する前）でも等しい
        _P=np.array([_c-_a*np.sqrt(1-_u**2),_b*_u]); _t=_refr(np.array([1.,0]),np.array([(_P[0]-_c)/_a**2,_P[1]/_b**2]),1/_n)
        assert abs(_t[0]*(-_P[1])-_t[1]*(_f-_P[0]))<1e-12 and abs(_n*np.hypot(_f-_P[0],_P[1])-(_n*_f-_P[0]))<1e-12
    for _u in (.05,.4,.8,.97):                             # 双曲面：F から出た光が x 軸に平行になる
        _q=_u*np.arccos(1/_n); _r=float(_rp.subs({**_s,th:_q})); _d=np.array([np.cos(_q),np.sin(_q)])
        assert _r>0 and abs(_refr(_d,_d-np.array([_n,0]),1/_n)[1])<1e-12
    assert float(_rp.subs({**_s,th:np.arccos(1/_n)+.01}))<0       # θ_max を超えると境界面の点が無い
assert sp.simplify(n/f-(n-1)/_R1)==0 and sp.simplify(1/g-(n-1)/_R2)==0      # 近軸公式で a→∞ なら b=f、b→∞ なら a=g
