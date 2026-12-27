# T20193-1: spherical fishbowl (water n, radius r), paraxial apparent position, verified by exact ray tracing
import sympy as sp, numpy as np
n,r,a,b=sp.symbols('n r a b',positive=True)
bexpr=sp.solve(sp.Eq(n/a-1/b,(n-1)/r),b)[0]; print('b(a)=',sp.simplify(bexpr))
print('center:',sp.simplify(bexpr.subs(a,r)),' far wall:',sp.simplify(bexpr.subs(a,2*r)),' n=4/3:',sp.simplify(bexpr.subs({a:2*r,n:sp.Rational(4,3)})))
m=sp.simplify(n*bexpr/a); print('lateral magnification m=n b/a:',m,' center:',sp.simplify(m.subs(a,r)),' far n=4/3:',sp.simplify(m.subs({a:2*r,n:sp.Rational(4,3)})))
print('b-a (n=4/3):',sp.factor(sp.simplify((bexpr-a).subs(n,sp.Rational(4,3)))))
print('fixed points b=a:',sp.solve(sp.Eq(bexpr,a),a))
# exact ray tracing: point source on axis at distance a inside from front vertex; vertex at x=0, center at x=-r? use coordinates:
# observer on +x side (air). sphere center at (-r,0), front vertex at (0,0). source at (-a,0).
def apparent(a,n,r=1.0,h=1e-4):
    # ray from source hitting sphere at height h near vertex
    xP=-r+np.sqrt(r*r-h*h); P=np.array([xP,h]); Sx=np.array([-a,0.])
    d=P-Sx; d/=np.linalg.norm(d)
    N=(P-np.array([-r,0.]))/r  # outward normal
    cos_i=np.dot(d,N); eta=n/1.0
    k=1-eta**2*(1-cos_i**2)
    t=eta*d+(np.sqrt(k)-eta*cos_i)*N   # refracted dir (Snell vector form)
    # backward extension intersect axis y=0: P + s t, y=0 -> s=-h/t_y
    s=-P[1]/t[1]; X=P[0]+s*t[0]; return -X  # apparent depth from vertex
for nn in [4/3,1.5]:
    for aa in [0.3,1.0,1.7,2.0]:
        print(nn,aa,apparent(aa,nn), float(bexpr.subs({n:nn,a:aa,r:1})))
# n>2 at far wall: real image in front
print('n=2.5 far wall exact:',apparent(2.0,2.5),' formula:',float(bexpr.subs({n:2.5,a:2,r:1})))
# lateral magnification by tracing chief ray through center (undeviated) : object at a off-axis height y0
def mag(aa,nn,rr=1.0):
    bb=float(bexpr.subs({n:nn,a:aa,r:rr})); a_,r_=aa,rr
    # ray through center undeviated: from object (-a, y0) through center (-r,0); image lies on this line at x=-b
    y0=1e-3; slope=(0-y0)/(-r_-(-a_))
    yi=y0+slope*(-bb-(-a_)); return yi/y0
print('mag far wall n=4/3:',mag(2.0,4/3))
# two-ray exact check of magnification for a small fish at the centre (off-axis point (-r, y0))
def refr(Sp,ang,nn,rr=1.0):
    d=np.array([np.cos(ang),np.sin(ang)]); c=np.array([-rr,0.])
    # intersect ray Sp + s d with circle |X-c|=rr (forward, front side)
    oc=Sp-c; B=np.dot(oc,d); Cc=np.dot(oc,oc)-rr*rr; s=-B+np.sqrt(B*B-Cc); P=Sp+s*d
    N=(P-c)/rr; ci=np.dot(d,N); k=1-nn**2*(1-ci**2); t=nn*d+(np.sqrt(k)-nn*ci)*N
    return P,t
def image(Sp,nn):
    P1,t1=refr(Sp,0.002,nn); P2,t2=refr(Sp,-0.002,nn)
    A=np.array([t1,-t2]).T; s=np.linalg.solve(A,P2-P1); return P1+s[0]*t1
y0=1e-3
for nn in [4/3]:
    I=image(np.array([-1.0,y0]),nn); print('centre fish image:',I,' mag=',I[1]/y0)
    I=image(np.array([-2.0+1e-9,y0]),nn); print('far-wall fish image:',I,' mag=',I[1]/y0)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_sig=lambda z,k: float(f'{float(z):.{k-1}e}')                # 有効数字 k 桁（答えの桁）に丸めてから比べる
def _cmp(tab):                                               # 名前、計算、答え、値の組、（許容誤差）
    for nm,c,w,vs,*tl in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_),*tl), nm
from scipy.optimize import brentq
_y=sp.symbols('y',positive=True)
_ph=_y/r; _i=_y/a-_ph; _be=_y/(_ph+n*_i)                     # 法線の傾き y/r、水中での入射角 y/a-y/r、空気中の角はその n 倍。b=y/(光軸となす角)
_me=(_be-r)/(a-r)                                            # O を通る光線は直進する：像の高さ／魚の高さ
_mc=sp.limit(_me,a,r); _W={a:2*r,n:sp.Rational(4,3)}
_vals=[{n:1.37,r:.83}, {n:1.61,r:2.3}]
check(__file__, [('3','見かけの大きさ（倍）',_mc), ('4','Vからの距離',_be.subs(_W)), ('4','見かけの大きさ',_me.subs(_W))], vals=_vals)
_vs=[{n:1.37,r:.83,a:.41,_y:.01}, {n:1.61,r:2.3,a:3.9,_y:.02}]
_n5=sp.solve(sp.numer(sp.together(1/_be.subs(a,2*r))),n); assert len(_n5)==1
_tex=[('1 式',n/a-1/_be,(n-1)/r,_vs), ('2 m',_me,n*_be/a,_vs), ('3 位置',_be.subs(a,r),r,_vs), ('5 境界',_n5[0],2,[{}])]
_cmp(_tex)
assert all(_ok(apparent(_a,_n),_be.subs({n:_n,a:_a,r:1}),1e-5) for _n in (4/3,1.5,2.5) for _a in (.3,1.,1.7,2.))      # スネルの法則どおりの光線追跡
for _a,_m in ((-1.,4/3),(-2.+1e-9,2.)):                      # 2本の光線の交点：中心の魚と W の魚
    _I=image(np.array([_a,y0]),4/3); assert _ok(_I[1]/y0,_m,1e-3) and _ok(-_I[0],{-1.:1}.get(_a,3),1e-3)
assert all((apparent(2.,_n)<0)==(_n>2) for _n in np.arange(1.01,4,.0137))                                       # (5) 像が手前（b<0）になるのは n'>2 だけ
_as=np.linspace(1e-3,2,1997); _df=np.array([apparent(_a,4/3)-_a for _a in _as])                              # (6) 総当たり：b=a は V の極限と O だけ
_rt=[brentq(lambda q: apparent(q,4/3)-q,_as[j],_as[j+1]) for j in range(len(_as)-1) if _df[j]*_df[j+1]<0]
assert len(_rt)==1 and _ok(_rt[0],1,1e-6) and abs(_df[0])<1e-3 and sp.limit(_be,a,0)==0
assert all(_df[_as<.999]<0) and all(_df[_as>1.001]>0)        # 手前に見えるのは 0<a<r
