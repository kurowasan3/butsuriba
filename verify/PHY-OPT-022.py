# K20193-1: multiple-beam interference in a film (Fabry-Perot)
import numpy as np, sympy as sp
def trans(p1,p2,delta,K=4000):
    # amplitude: q1 q2' * sum (p1 p2 e^{i delta})^k ; with q1q1'=1-p1^2 ... use t=sqrt products
    t=np.sqrt((1-p1**2)*(1-p2**2))
    s=sum((p1*p2*np.exp(1j*delta))**kk for kk in range(K))
    return abs(t*s)**2
def refl(p1,p2,delta,K=4000):
    # first reflection at A from outside: -p1 ; others: (1-p1^2) p2 e^{i delta} sum (p1p2 e^{i delta})^k
    s=sum((p1*p2*np.exp(1j*delta))**kk for kk in range(K))
    return abs(-p1+(1-p1**2)*p2*np.exp(1j*delta)*s)**2
p=np.sqrt(0.8)
for dl in [0,0.3,np.pi]:
    formula=(1-p**2)**2/(1-2*p**2*np.cos(dl)+p**4)
    print('delta',dl,'series',trans(p,p,dl),'formula',formula,'R+T',trans(p,p,dl)+refl(p,p,dl))
print('min/max',trans(p,p,np.pi)/trans(p,p,0),'=1/81?',1/81)
# data inversion
l1,l2=480e-9,600e-9
twonD=1/(1/l1-1/l2); print('2nD nm',twonD*1e9,'orders',twonD/l1,twonD/l2,'D(n=1.5) nm',twonD/3*1e9)
# FWHM near 600 nm exact
lam=np.linspace(580e-9,620e-9,400001)
I=np.array([(1-p**2)**2/(1-2*p**2*np.cos(2*np.pi*twonD/l)+p**4) for l in lam])
sel=lam[I>=0.5]; print('FWHM nm',(sel.max()-sel.min())*1e9)
dl=(1-p**2)/p; print('approx FWHM',dl*(600e-9)**2/(2*np.pi*twonD)*2*1e9)
# reflection at resonance
print('R at resonance',refl(p,p,0))
# unequal
p1,p2=np.sqrt(0.8),np.sqrt(0.2)
print('Tpeak unequal',trans(p1,p2,0),'formula',(1-p1**2)*(1-p2**2)/(1-p1*p2)**2,'R',refl(p1,p2,0))
x,y=sp.symbols('x y',positive=True)
print(sp.factor(1-(1-x**2)*(1-y**2)/(1-x*y)**2))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_sig=lambda z,k: float(f'{float(z):.{k-1}e}')                # 有効数字 k 桁（答えの桁）に丸めてから比べる
def _cmp(tab):                                               # 名前、計算、答え、値の組、（許容誤差）
    for nm,c,w,vs,*tl in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_),*tl), nm
from scipy.optimize import brentq
_ms=sp.symbols('m_s'); _mo=sp.solve(sp.Eq(_ms*600,(_ms+1)*480),_ms)[0]                 # 隣り合う極大：2nD = m*600 = (m+1)*480
_Dn=_mo*600/(2*sp.Rational(3,2))
_pp=brentq(lambda q: trans(q,q,np.pi,1500)/trans(q,q,0,1500)-1/81,.3,.98)                # 級数の和の極小／極大 = 1/81
_it=lambda l: trans(p,p,2*np.pi*float(2*sp.Rational(3,2)*_Dn)/l,400)-.5
_w=brentq(_it,600,615)-brentq(_it,585,600); print('半値幅 nm',_w)
check(__file__, [('2','D',_Dn), ('2','m',_mo), ('2','p^2',_pp**2), ('4','半値幅',_sig(_w,2)), ('5','I_T',lambda s: s['I_0']*trans(s['p_1'],s['p_2'],0))],
      vals=[{'p_1':.83,'p_2':.41,'I_0':1.7}, {'p_1':.37,'p_2':.92,'I_0':.6}])
_f1=lambda q,z: (1-q**2)**2/(1-2*q**2*np.cos(z)+q**4)
_Rs=lambda q: sum((1-q**2)*q*q**(2*j) for j in range(2000))                            # R_1+R_2+…（極大、入射光の振幅 1）
_tex=[('1 I_T a',trans(.83,.83,1.1),_f1(.83,1.1),[{}]), ('1 I_T b',trans(.41,.41,2.7),_f1(.41,2.7),[{}]), ('3 和 a',_Rs(.83),.83,[{}]), ('3 和 b',_Rs(.41),.41,[{}]),
      ('4 半値幅 3桁',_sig(_w,3),10.7,[{}]), ('5 値',trans(p1,p2,0),sp.Rational(4,9),[{}]), ('5 値 2桁',_sig(trans(p1,p2,0),2),.44,[{}])]
_cmp(_tex)
assert _ok((sel.max()-sel.min())*1e9,_w,1e-4) and refl(p,p,0)<1e-12 and all(_ok(trans(_a,_b,z)+refl(_a,_b,z),1) for _a,_b,z in ((.83,.41,1.1),(.5,.9,2.)))
_z=np.linspace(-np.pi,np.pi,201); assert all(np.argmax([trans(_a,_b,z,300) for z in _z])==100 for _a,_b in ((.83,.41),(.5,.9)))      # 極大は δ=0（2π の整数倍）
_g=np.arange(.05,.96,.1); assert all((trans(_a,_b,0,600)>1-1e-9)==(_a==_b) for _a in _g for _b in _g)                              # I_0 になるのは p1=p2 だけ
_vis=[2400/j for j in range(1,30) if 480<=2400/j<=600]; assert _vis==[600,480]            # 間に別の極大はない
