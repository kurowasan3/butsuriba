# J086-1: isosceles prism (apex alpha, index n) on liquid (n_L); horizontal ray into AB, reflection at base, exit AC
import numpy as np, sympy as sp
def refract(dvec,nrm,n1,n2):
    # nrm: unit normal pointing into incident side (against dvec)
    c=-np.dot(nrm,dvec); r=n1/n2; k=1-r*r*(1-c*c)
    if k<0: return None
    return r*dvec+(r*c-np.sqrt(k))*nrm
def trace(alpha,n,nL,yin=0.25):
    H=1.0; half=H*np.tan(alpha/2)  # apex at (0,H), base from (-half,0) to (half,0)
    B=np.array([-half,0]);A=np.array([0,H]);C=np.array([half,0])
    # entry point on AB at height yin*H
    P=B+(A-B)*yin; d=np.array([1.0,0])
    tAB=(A-B)/np.linalg.norm(A-B); nAB=np.array([-tAB[1],tAB[0]])  # outward normal (left-up)
    inc=np.degrees(np.arccos(abs(np.dot(d,nAB))))
    d1=refract(d,nAB,1.0,n)
    th1=np.degrees(np.arccos(abs(np.dot(d1,nAB))))
    # hit base y=0
    t=-P[1]/d1[1]; Q=P+t*d1
    th2=np.degrees(np.arccos(abs(d1[1])))
    tir = n*np.sin(np.radians(th2))>nL
    d2=np.array([d1[0],-d1[1]])
    # hit AC: line through C and A
    tAC=(A-C)/np.linalg.norm(A-C); nAC=np.array([tAC[1],-tAC[0]])  # outward right-up
    # solve Q+s d2 = C + w tAC
    M=np.array([d2,-tAC]).T; s,w=np.linalg.solve(M,C-Q)
    d3=refract(d2,-nAC,n,1.0)
    return inc,th1,th2,tir,Q,d3,w
alpha=np.radians(90); n=1.50
inc,th1,th2,tir,Q,d3,w=trace(alpha,n,1.33,0.2)
print('inc',inc,' th1',th1,' formula',np.degrees(np.arcsin(np.sin(alpha/2)/n)),' th2',th2, 'TIR',tir,' exit dir',d3, 'Q',Q,'w on AC',w)
N=lambda n,a: np.cos(a/2)*np.sqrt(n*n-np.sin(a/2)**2)+np.sin(a/2)**2
print('n sin th2 =',n*np.sin(np.radians(th2)),' formula N',N(n,alpha))
# inverse: n* = 1.47 -> n
ns=1.42; a=alpha
nrec=np.sqrt(((ns-np.sin(a/2)**2)/np.cos(a/2))**2+np.sin(a/2)**2); print('n from n*=1.42:',nrec, ' check N',N(nrec,a))
# monotonic in n
print([round(N(x,a),4) for x in (1.3,1.4,1.5,1.6)])
# symbolic identity n cos(a/2 - th1)
nn,aa=sp.symbols('n a',positive=True); th=sp.asin(sp.sin(aa/2)/nn)
print(sp.simplify(sp.expand_trig(nn*sp.cos(aa/2-th)) - (sp.cos(aa/2)*sp.sqrt(nn**2-sp.sin(aa/2)**2)+sp.sin(aa/2)**2)))
# red vs violet example
for nc in (1.51,1.53):
    print(nc, N(nc,a))
# alpha=90 glass 1.5
print('alpha90 n1.5',N(1.5,np.pi/2))
# range of entry heights that hit base before AC
for yin in (0.1,0.2,0.3,0.4,0.45,0.5):
    r=trace(alpha,n,1.33,yin); print(yin,'Q x',r[4][0], ' within base?',abs(r[4][0])<np.tan(alpha/2),' exit dir',r[5],' w on AC (0..len)',r[6])

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_sig=lambda z,k: float(f'{float(z):.{k-1}e}')                # 有効数字 k 桁（答えの桁）に丸めてから比べる
def _cmp(tab):                                               # 名前、計算、答え、値の組、（許容誤差）
    for nm,c,w,vs,*tl in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_),*tl), nm
from scipy.optimize import brentq
_nc=brentq(lambda q: q*np.sin(np.radians(trace(np.pi/2,q,1.42,.2)[2]))-1.42,1.2,2.); print('n =',_nc)      # 光線追跡で n sinθ2 = 1.42 になる n
check(__file__, [('1','入射角',lambda s: np.radians(trace(s['alpha'],1.5,1.3,.1)[0])), ('4','n',_sig(_nc,3))], vals=[{'alpha':1.1}, {'alpha':1.9}])
_t=[(_a,_n)+tuple(np.radians(trace(_a,_n,1.3,.1)[1:3])) for _a,_n in ((1.1,1.47),(1.9,1.62))]              # α, n, θ1, θ2（追跡した光線の角）
_tex=[(f'{_nm} {_j}',_c(*_u),_f(*_u),[{}]) for _j,_u in enumerate(_t) for _nm,_c,_f in [
      ('1 屈折の式',lambda A_,q,t1,t2: q*np.sin(t1),lambda A_,q,t1,t2: np.sin(A_/2)), ('2 θ2',lambda A_,q,t1,t2: t2,lambda A_,q,t1,t2: np.pi/2-A_/2+t1),
      ('2 条件',lambda A_,q,t1,t2: q*np.sin(t2),lambda A_,q,t1,t2: np.cos(A_/2)*np.sqrt(q*q-np.sin(A_/2)**2)+np.sin(A_/2)**2)]]
_cmp(_tex)
for _a,_n in ((1.1,1.47),(np.pi/2,1.5),(1.9,1.62)):          # (3) 出る向きは BC に平行、上下は入れかわる
    _lo,_hi=trace(_a,_n,1.,.05),trace(_a,_n,1.,.15)
    assert all(q[3] and abs(q[4][0])<np.tan(_a/2) and 0<q[6]<1/np.cos(_a/2) and np.allclose(q[5],[1,0],atol=1e-12) for q in (_lo,_hi)) and _lo[6]>_hi[6]
    _b=_n*np.sin(np.radians(_lo[2])); assert trace(_a,_n,_b-1e-9,.05)[3] and not trace(_a,_n,_b+1e-9,.05)[3]
assert not trace(np.pi/2,1.51,1.45,.2)[3] and trace(np.pi/2,1.53,1.45,.2)[3]      # (5) 赤は全反射せず、紫は全反射
