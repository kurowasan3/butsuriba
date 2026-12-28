# J088-1: two facing concave mirrors (focal f each), vertex distance D; object at lower vertex; image after upper->lower reflections at upper vertex (hole)
import sympy as sp, numpy as np
D,f=sp.symbols('D f',positive=True)
b1=f*D/(D-f); a2=D-b1; b2=sp.simplify(f*a2/(a2-f))
print('b2(D)=',sp.factor(b2))
print('solutions b2=D:',sp.solve(sp.Eq(b2,D),D), ' limit D->f of b2:',sp.limit(b2,D,f))
m=sp.simplify((-b1/D)*(-b2/a2)); print('m(D)=',sp.factor(m),' at 3f',m.subs(D,3*f),' limit D->f',sp.limit(m,D,f))
print('intermediate image at D=3f: b1=',b1.subs(D,3*f))
# unfolded paraxial matrix check (mirror = lens f), propagate D between
def sysmat(Dv,fv):
    T=lambda L: np.array([[1,L],[0,1]]); Lm=lambda F: np.array([[1,0],[-1/F,1]])
    return T(Dv)@Lm(fv)@T(Dv)@Lm(fv)@T(Dv)   # object -> upper -> lower -> back to upper vertex plane
for Dv in (1.0,3.0,2.0):
    M=sysmat(Dv,1.0); print('D/f=',Dv,' B element (0 means imaging at hole)',M[0,1],' A (magnification)',M[0,0])
# exact ray tracing with spherical mirrors R=2f, small object height and finite apertures
def trace_exact(Dv,R,h0,slope):
    # axis z upward; lower mirror vertex z=0 center at z=R ; upper mirror vertex z=Dv center at z=Dv-R
    p=np.array([h0,0.0]); dvec=np.array([slope,1.0]); dvec/=np.linalg.norm(dvec)
    for (zc,sign) in ((Dv-R,+1),(R,-1)):
        # intersect sphere |p - (0,zc)|=R, choose the cap near vertex
        c=np.array([0,zc]); oc=p-c; bq=np.dot(oc,dvec); cq=np.dot(oc,oc)-R*R
        disc=np.sqrt(bq*bq-cq); ts=[-bq-disc,-bq+disc]; ts=[t for t in ts if t>1e-9]
        # choose point with z nearest the vertex region
        pts=[p+t*dvec for t in ts]; vz=Dv if sign>0 else 0.0
        q=min(pts,key=lambda P: abs(P[1]-vz)); nrm=(q-c)/R
        dvec=dvec-2*np.dot(dvec,nrm)*nrm; p=q
    # propagate to plane z=Dv
    t=(Dv-p[1])/dvec[1]; return (p+t*dvec)[0]
R=2.0
for Dv in (1.0,3.0):
    xs=[trace_exact(Dv,R,1e-3,s) for s in (-0.02,-0.01,0.01,0.02)]
    print('D=',Dv,' ray heights at hole plane for object h=1e-3:',xs)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_sig=lambda z,k: float(f'{float(z):.{k-1}e}')                # 有効数字 k 桁（答えの桁）に丸めてから比べる
def _cmp(tab):                                               # 名前、計算、答え、値の組、（許容誤差）
    for nm,c,w,vs,*tl in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_),*tl), nm
from scipy.optimize import brentq
_vals=[{f:1.3,D:4.7}, {f:2.1,D:.6}]
_so=sp.solve(sp.Eq(b2,D),D)
check(__file__, [('1','b_1',sp.solve(1/D+1/sp.Symbol('b')-1/f,sp.Symbol('b'))[0]), ('1','倍率',-b1/D), ('2','b_2',b2), ('3','D',_so)], vals=_vals)
_bd=sorted(sp.solve(sp.denom(sp.together(m)),D),key=lambda q: float(q.subs(f,1))); assert len(_bd)==2      # 倍率の符号が変わる D
_tex=[('3 倍率 f',sp.limit(m,D,f),-1,[{}]), ('3 倍率 3f',m.subs(D,3*f),1,_vals), ('4 下',_bd[0],(3-sp.sqrt(5))/2*f,_vals), ('4 上',_bd[1],(3+sp.sqrt(5))/2*f,_vals)]
_cmp(_tex)
def _roots(g,hi=30.,k=6001):                                 # 総当たり：符号が変わるところを全部さがす（f=1）
    q=np.linspace(1e-3,hi,k); v=[g(z) for z in q]; return [brentq(g,q[j],q[j+1]) for j in range(k-1) if v[j]*v[j+1]<0]
def _bf(Dv):                                                 # M1 で反射した直後までの光線行列（像の倍率は 1/M22）
    T_=np.array([[1,Dv],[0,1]]); K_=np.array([[1,0],[-1,1]]); return K_@T_@K_@T_
assert np.allclose(_roots(lambda q: sysmat(q,1.)[0,1]),[1,3])                             # 穴の位置に結像する D は f と 3f だけ
assert _ok(sysmat(1.,1.)[0,0],-1) and _ok(sysmat(3.,1.)[0,0],1)
assert np.allclose(_roots(lambda q: _bf(q)[1,1]),[(3-5**.5)/2,(3+5**.5)/2])
for _D in (.1,.37,.39,.8,1.7,2.2,2.6,2.63,5.,40.):
    _M=_bf(_D); assert _ok(1/_M[1,1],m.subs({D:_D,f:1})) and _ok(-_M[0,1]/_M[1,1],b2.subs({D:_D,f:1})) and (_M[1,1]>0)==(_D<(3-5**.5)/2 or _D>(3+5**.5)/2)
for _D,_m in ((1.,-1),(3.,1)):                               # 球面での反射を厳密に追跡：±s の平均の高さ／物体の高さ
    _h=[np.mean([trace_exact(_D,2.,1e-3,_s),trace_exact(_D,2.,1e-3,-_s)])/1e-3 for _s in (.001,.002)]; assert all(_ok(q,_m,1e-3) for q in _h), _h
