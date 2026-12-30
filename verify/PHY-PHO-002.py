# N56-1 photoelectric charging of an isolated parallel-plate capacitor
import sympy as sp
h,nu,W,e,C,eps0,S,d,x=sp.symbols('h nu W e C epsilon_0 S d x',positive=True)
V1=(h*nu-W)/e
Q1=C*V1; N1=sp.simplify(Q1/e); print('N1=',N1)
# halve gap slowly with light on: V stays V1 (emission tops up), C->2C
Q2=2*C*V1; print('extra electrons',sp.simplify((Q2-Q1)/e))
# external work: F = Q^2/(2 eps0 S), Q=eps0 S V1/x ; agent force outward, displacement inward
Fx=(eps0*S*V1/x)**2/(2*eps0*S)
Wext=-sp.integrate(Fx,(x,d/2,d)); Wext=sp.simplify(Wext.subs(S,C*d/eps0)); print('W_ext=',Wext)
# energy balance: dU = Wext + (charge moved)*V1
dU=sp.Rational(1,2)*2*C*V1**2-sp.Rational(1,2)*C*V1**2
print('balance',sp.simplify(dU-(Wext+(Q2-Q1)*V1)))
# back to d in dark: Q fixed 2CV1 -> V=2V1 ; threshold nu2 for renewed flow
nu2=sp.solve(sp.Eq(h*x-W,2*e*V1),x)[0]; print('nu2=',sp.simplify(nu2))
# with nu2 light, after long time voltage -> (h nu2' - W)/e; check with nu3 = 3nu-?; also Wext for return d/2 -> d at fixed Q
Q=Q2; Wret=sp.integrate(Q**2/(2*eps0*S),(x,d/2,d)); print('W return',sp.simplify(Wret.subs(S,C*d/eps0)))

# 登録した答えとの照合（極板の電荷 Q と間隔 x を状態として、電子が届く限り移す操作を小刻みに追う）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
import numpy as np
from scipy.optimize import brentq
def _run(s):
    H,N0,W0,q,C0=[s[k] for k in (h,nu,W,e,C)]; D=.83; eS=C0*D           # D は初めの間隔、eS=ε0S
    volt=lambda Q,X: Q/eS*X                                             # K の電位−A の電位（K に +Q、A に −Q、一様な電場）
    en=lambda Q,X: (Q/eS)**2*eS*X/2                                     # 電場のエネルギー（ε0E²/2×体積）
    # 光電子（最大エネルギー、極板に垂直）が A に着くときの運動エネルギー。0 になるまで電荷がたまる
    left=lambda Q,X,f: H*f-W0-q*volt(Q,X)
    fill=lambda X: brentq(lambda Q:left(Q,X,N0),0,1e4,xtol=1e-14)
    Q1=fill(D); Q,Wx,Wl=Q1,0.,0.; xs=np.linspace(D,D/2,2001)
    for X0,X1 in zip(xs[:-1],xs[1:]):                                   # 電荷一定で少し動かし（外力の仕事）、その後に電子が移る（光がした仕事）
        Wx+=en(Q,X1)-en(Q,X0); Qn=max(Q,fill(X1)); Wl+=en(Qn,X1)-en(Q,X1); Q=Qn
    assert abs(Wx+Wl-(en(Q,D/2)-en(Q1,D)))<1e-9*Wl and Wx<0<Wl          # 収支が閉じる。外力の仕事は負
    V4=volt(Q,D); assert left(Q,D,N0)<0                                 # 間隔を戻すと、元の光では届かない
    f5=brentq(lambda f:left(Q,D,f),0,1e4); assert left(Q,D,f5*1.001)>0>left(Q,D,f5*.999) and H*f5>W0     # 境目より大きい側で届く
    F=lambda X: Q*Q/(2*eS); W4=np.trapezoid([F(X) for X in xs[::-1]],xs[::-1])     # (4) 引力 QE/2 に逆らう仕事
    return dict(V1=volt(Q1,D),Q1=-Q1,Q2=-Q,n=(Q-Q1)/q,W3=Wx,V4=V4,W4=W4,f5=f5)
_sets=[{h:1.3,nu:2.9,W:.71,e:.47,C:.83},{h:.61,nu:4.7,W:1.9,e:1.3,C:2.1}]
_R=[_run(s) for s in _sets]; _g=lambda k: (lambda s:_R[_sets.index(s)][k])
# (3) は刻みの幅の1次の誤差が残るので、力の積分（V=V1 を保つ引力）で比べ、刻みの計算とは 1e-3 で合うことを見る
_Vs=sp.Symbol('V_s',positive=True); _W3=-sp.integrate((C*d*_Vs/x)**2/(2*C*d),(x,d/2,d)).subs(_Vs,(h*nu-W)/e)
for s,r in zip(_sets,_R): assert abs(r['W3']/float(_W3.subs(s))-1)<1e-3
check(__file__,[('1','V_1',_g('V1')),('1','Q_1',_g('Q1')),('2','A の電荷',_g('Q2')),('2','電子の数',_g('n')),('3','仕事',_W3),
                ('4','電位差',_g('V4')),('4','仕事',_g('W4'))],vals=_sets)
_tex=[('5 振動数の境目','f5',2*nu-W/h)]
for _m,_k,_f in _tex:                                                   # 名前、計算、答え
    for s,r in zip(_sets,_R): assert abs(r[_k]/float(_f.subs(s))-1)<1e-6,_m
print('PHY-PHO-002：記述の式',len(_tex),'個と一致')
