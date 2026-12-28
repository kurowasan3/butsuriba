# K20233-1: chain of lossy polarizers rotating polarization by Theta
import numpy as np, sympy as sp
N,Th,t=sp.symbols('N Theta t',positive=True)
# Jones-type numeric simulation
def chain(Nn,tt,Thn):
    E=np.array([0.0,1.0]) # along y (components x,y)
    I0=1.0
    for k in range(1,Nn+1):
        ang=k*Thn/Nn
        u=np.array([np.sin(ang),np.cos(ang)])   # axis at angle from y
        E=np.sqrt(tt)*np.dot(E,u)*u
    return np.dot(E,E)
Thn=np.pi/2; tt=0.98
vals=[(Nn,chain(Nn,tt,Thn)) for Nn in range(1,40)]
best=max(vals,key=lambda p:p[1]); print('best N',best, ' neighbors',vals[best[0]-2],vals[best[0]])
for Nn in [3,10,11,12]:
    print(Nn,chain(Nn,tt,Thn), tt**Nn*np.cos(Thn/Nn)**(2*Nn))
Nstar=Thn/np.sqrt(np.log(1/tt)); print('N* approx',Nstar,' Imax approx',np.exp(-2*Thn*np.sqrt(np.log(1/tt))))
# series check of cos^(2N)(Theta/N)
x=sp.symbols('x',positive=True)  # x=1/N
expr=sp.log(sp.cos(Th*x))*2/x
print(sp.series(expr,x,0,3))
# t=1 lossless, N=2 polarizers each 45deg
print('ideal N=2',chain(2,1.0,np.pi/2),' N=3',chain(3,1.0,np.pi/2), 27/64)
# also: Theta=pi/2, t=0.98 single crossing impossible: N=1 -> 0

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_sig=lambda z,k: float(f'{float(z):.{k-1}e}')                # 有効数字 k 桁（答えの桁）に丸めてから比べる
def _cmp(tab):                                               # 名前、計算、答え、値の組、（許容誤差）
    for nm,c,w,vs,*tl in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_),*tl), nm
_q=sp.symbols('q',positive=True)                             # q=log(1/t)
_c1=sp.series(expr,x,0,2).removeO()                          # t=1 の log(I_N/I_0) を 1/N の1次まで
_lnI=-_q*N+_c1.subs(x,1/N)
_Ns=sp.solve(sp.diff(_lnI,N),N); assert len(_Ns)==1
_Im=sp.exp(sp.simplify(_lnI.subs(N,_Ns[0]))); _qt=sp.log(1/t)
_ch=[chain(_j,1.,np.pi/2) for _j in range(1,200)]; _Nm=1+next(j for j,z in enumerate(_ch) if z>=.9)       # 厳密な式で最小の N
_I0=sp.Symbol('I_0',positive=True)
_vals=[{_I0:1.7,t:.93,N:7,Th:.9,'Θ':.9}, {_I0:.6,t:.71,N:12,Th:1.4,'Θ':1.4}]
check(__file__, [('1','I_N',lambda s: s[_I0]*chain(s[N],s[t],s[Th])), ('2','log(I_N)',sp.log(_I0)+_c1.subs(x,1/N)), ('2','最小の N',_Nm),
      ('3','N',_Ns[0].subs(_q,_qt)), ('3','I_N/I_0',_Im.subs(_q,_qt)), ('4','N',best[0]), ('4','I_N/I_0',_sig(best[1],2))], vals=_vals)
assert _Nm==int(np.ceil(9.87/4/.105)) and all(z>=.9 for z in _ch[_Nm-1:])                                # 問題の近似値で求めても同じ N
assert all(_ok(_j*np.log(chain(_j,1.,_T)),-_T**2,1e-5) for _j,_T in ((2000,.9),(3000,np.pi/2)))           # N が大きいとき N*log(I_N/I_0) → -Θ^2
assert best[0]==min((9,10,11,12,13),key=lambda j: abs(j-Nstar)) and _ok(best[1],_Im.subs({_q:.0202,Th:np.pi/2}),1e-2)
assert sp.simplify(_Im.subs(Th,Th/2)**2/_Im)==1              # (5) 半分ずつの2段の積＝1段の最適値（N は実数）
_h=max(chain(_j,tt,np.pi/4) for _j in range(1,40)); print('(5) N を整数に限ると 2段',_h**2,' 1段',best[1]); assert 0<best[1]-_h**2<5e-3*best[1]
