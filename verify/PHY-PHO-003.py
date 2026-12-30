# N57-1 Compton: successive scatterings
import sympy as sp
E0,E,m,c,th,a,N=sp.symbols('E0 E m c theta alpha N',positive=True)
mc2=sp.Symbol('M',positive=True)  # mc^2
def scat(Ein,ang): return 1/(1/Ein+(1-sp.cos(ang))/mc2)
# (1) max KE
K=sp.simplify(E0-scat(E0,sp.pi)); print('(1) Kmax =',sp.factor(K))
# (2) 90deg photon = E0/3
sol=sp.solve(sp.Eq(scat(E0,sp.pi/2),E0/3),E0); print('(2) E0 =',sol)
E0v=2*mc2
# (3) recoil angle via momentum conservation, independent: solve vector eq
Ep=scat(E0v,sp.pi/2); px=E0v; py=Ep  # electron momentum*c components (photon goes -y)
print('(3) tan phi =',sp.simplify(py/px))
# full relativistic check of Compton formula (independent): energy & momentum conservation
Ein,Eout,phi=sp.symbols('Ein Eout phi',positive=True)
pe2=(Ein**2+Eout**2-2*Ein*Eout*sp.cos(th))  # (pc)^2
poly=sp.expand((Ein+mc2-Eout)**2-(mc2**2+pe2))
s=sp.solve(poly,Eout); print('rel check 1/Eout-1/Ein =',[sp.simplify(1/x-1/Ein) for x in s])
# (4) two steps alpha vs single 2alpha
d=sp.simplify(2*(1-sp.cos(a))-(1-sp.cos(2*a))); print('(4) diff 1/E (two-step - single)*mc2 =',sp.factor(sp.expand_trig(d)))
# (5) N steps pi/N, E0=2mc2
EN=1/(1/E0v+N*(1-sp.cos(sp.pi/N))/mc2)
for n in [1,2,3,4,6,10,100]: print(n, float(EN.subs(N,n)/mc2))
print('limit', sp.limit(EN/mc2,N,sp.oo))
# numeric sequential simulation with explicit momentum bookkeeping (independent): track photon through N electrons
import numpy as np
def sim(n):
    Eph=2.0
    for k in range(n):
        al=np.pi/n
        # solve energy-momentum exact relativistic numerically
        from scipy.optimize import brentq
        f=lambda Eo: (Eph+1-Eo)-np.sqrt(1+Eph**2+Eo**2-2*Eph*Eo*np.cos(al))
        Eph=brentq(f,1e-9,Eph)
    return Eph
print([round(sim(n),6) for n in [1,2,3,4,6,10,100]])

# 登録した答えとの照合（与えられた式を使わず、エネルギーと運動量の保存を成分で解く。エネルギーの単位は mc²）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq, minimize_scalar
def _sc(Ei,t):                                       # 散乱後の光子のエネルギーと電子の運動量（×c）。光子は −y 側へ角 t
    pe=lambda Eo: (Ei-Eo*np.cos(t), Eo*np.sin(t))
    Eo=brentq(lambda Eo: Ei+1-Eo-np.sqrt(1+pe(Eo)[0]**2+pe(Eo)[1]**2),1e-12,Ei*(1+1e-12)+1e-12,xtol=1e-15,rtol=1e-14); return Eo,pe(Eo)
def _chain(E,ts):
    for t in ts: E=_sc(E,t)[0]
    return E
_t=np.linspace(0,np.pi,721)[1:]
def _Kmax(E):                                        # (1) 角を走査して最大を探す
    k=[E-_sc(E,t)[0] for t in _t]; assert np.argmax(k)==len(_t)-1; return k[-1]
_E0=brentq(lambda E:_sc(E,np.pi/2)[0]-E/3,.1,50)     # (2)
_px,_py=_sc(_E0,np.pi/2)[1]; assert _px>0 and _py>0  # (3) 電子は光子と反対側（+y）
for _a in np.radians(np.linspace(1,89.9,90)): assert _chain(_E0,[_a]*2)>_sc(_E0,2*_a)[0]*(1+1e-9)      # (4) 90°未満では (ア) が大きい
assert abs(_chain(_E0,[np.pi/2]*2)/_sc(_E0,np.pi)[0]-1)<1e-12                                          #     90°では等しい
_EN=lambda n:_chain(_E0,[np.pi/n]*n)
_l=[_EN(n) for n in (1000,2000,4000)]; _lim=(8*_l[2]-6*_l[1]+_l[0])/3      # (5) ずれの 1/N と 1/N² の項を消して極限を出す
assert _l[0]<_l[1]<_l[2]<_lim
_mc=lambda k:(lambda s:k*s['m']*s['c']**2)
_sets=[{'m':.83,'c':1.7,'E_0':2.9},{'m':1.9,'c':.71,'E_0':.37}]
check(__file__,[('1','最大値',lambda s:_mc(_Kmax(s['E_0']/_mc(1)(s)))(s)),('2','E_0',_mc(_E0)),('3','tanφ',_py/_px),
                ('5','E_1',_mc(_EN(1))),('5','E_2',_mc(_EN(2))),('5','E_3',_mc(_EN(3))),('5','極限',_mc(_lim))],vals=_sets)
_tex=[('5 E_N',_EN,lambda n:2/(1+2*n*(1-np.cos(np.pi/n))))]
for _m,_c,_f in _tex:                                # 名前、計算、答え（mc² 単位）
    for _n in (1,2,3,4,5,7,12,50): assert abs(_f(_n)/_c(_n)-1)<1e-9,(_m,_n)
print('PHY-PHO-003：記述の式',len(_tex),'個と一致、極限',_lim)
