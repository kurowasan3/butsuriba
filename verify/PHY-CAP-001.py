import sympy as sp
e0,S,d,V0,q,x=sp.symbols('epsilon_0 S d V_0 q x',positive=True)
E1,E2=sp.symbols('E1 E2')
s=sp.solve([sp.Eq(e0*S*(E1-E2),q),sp.Eq(E1*x+E2*(3*d-x),V0)],[E1,E2])
C0=e0*S/(3*d)
print('E1=',sp.factor(s[E1]),' E2=',sp.factor(s[E2]))
VM=sp.expand(s[E1]*x); print('V_M=',VM)
QA=sp.factor(e0*S*s[E2]); print('Q_A=',QA, ' check C0V0 - qx/3d:',sp.simplify(QA-(C0*V0-q*x/(3*d))))
print('V_M>V0 boundary:',sp.solve(sp.Eq(VM,V0),x))
# max of V_M
xm=sp.solve(sp.diff(VM,x),x); print('V_M max at',xm, ' value',sp.factor(VM.subs(x,xm[0])))
# move d->2d
dQ=sp.simplify(QA.subs(x,2*d)-QA.subs(x,d)); print('dQ_A=',dQ)
U=e0*S/2*(s[E1]**2*x+s[E2]**2*(3*d-x))
dU=sp.simplify(U.subs(x,2*d)-U.subs(x,d)); print('dU=',dU)
Wb=V0*dQ; Wext=sp.simplify(dU-Wb); print('W_battery=',Wb,' W_ext=',Wext)
# force method: force on M upward needed = q*(E1+E2)/2 (field downward)
F=sp.simplify(q*(s[E1]+s[E2])/2)
print('W_ext by force integral:',sp.simplify(sp.integrate(F,(x,d,2*d))))
C0s=sp.symbols('C_0',positive=True)
sub={S:3*d*C0s/e0}
Ux=sp.factor(sp.simplify(U.subs(sub))); print('U(x)=',Ux, ' expanded',sp.expand(Ux))
print('U(d)=',sp.factor(Ux.subs(x,d)),' U(2d)=',sp.factor(Ux.subs(x,2*d)))
qq=2*C0s*V0
print('with q=2C0V0: VM>V0 for x>',sp.solve(sp.Eq(VM.subs(sub).subs(q,qq),V0),x),' max',sp.solve(sp.diff(VM.subs(sub).subs(q,qq),x),x), sp.simplify(VM.subs(sub).subs(q,qq).subs(x,9*d/4)))
print('E1,E2 in C0:',sp.expand(s[E1].subs(sub)),'|',sp.expand(s[E2].subs(sub)))
print('E2 at x=d,2d (q=2C0V0):',[sp.simplify(s[E2].subs(sub).subs(q,qq).subs(x,X)) for X in (d,2*d)])
print('E1 at x=d,2d:',[sp.simplify(s[E1].subs(sub).subs(q,qq).subs(x,X)) for X in (d,2*d)])

# 登録した答えとの照合（3枚の帯電した面の重ね合わせで解き直す。電気量は A が QA、M が q、B が QB）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
import numpy as np
from scipy.integrate import solve_ivp
_QA,_QB=sp.symbols('Q_A Q_B',real=True); _eS=3*d*C0s
_e1=(_QA+q-_QB)/(2*_eS); _e2=(_QA-q-_QB)/(2*_eS)          # 下向きの電場：面の上側の電荷は下へ、下側は上へ Q/(2εS)
_sol=sp.solve([_e1*x+_e2*(3*d-x)-V0, _QA+q+_QB],[_QA,_QB],dict=True)[0]      # 電池の電位差と、外側の電場 0（B は接地、端の効果なし）
_E1,_E2,_VM,_qa,_qb=[sp.simplify(w.subs(_sol)) for w in (_e1,_e2,_e1*x,_QA,_QB)]
_U=(_qa*V0+q*_VM)/2                                       # 静電エネルギー ΣQV/2（B は電位 0）
_Fd=q*(_qa-_qb)/(2*_eS)                                   # A、B の電荷が M におよぼす力（下向き正）
_p2={q:2*C0s*V0}
_f=sp.lambdify(x,(_VM/V0).subs(_p2).subs(d,1).simplify(),'numpy')
_xx=np.linspace(0,3,30001)[1:-1]; _hi=_xx[_f(_xx)>1+1e-12]  # (3) 0<x<3d の全体を走査
assert np.all(np.diff(_hi)<1.5e-4)                          # V_M>V0 の範囲はひと続き
_xm=_xx[np.argmax(_f(_xx))]
_dQ=(_qa.subs(x,2*d)-_qa.subs(x,d)).subs(_p2); _dU=(_U.subs(x,2*d)-_U.subs(x,d)).subs(_p2)
_Wx=sp.integrate(sp.expand(_Fd.subs(_p2)),(x,d,2*d))        # 外力の仕事（力の積分）
assert sp.simplify(_Wx+V0*_dQ-_dU)==0                       # 外力＋電池＝静電エネルギーの変化
assert sp.simplify(_U-_eS/2*(_E1**2*x+_E2**2*(3*d-x)))==0   # 電場のエネルギーとも一致
_sets=[{V0:1.7,q:.83,C0s:.37,d:.61,x:1.13},{V0:.9,q:2.9,C0s:1.4,d:1.3,x:.47}]
check(__file__, [('1','E_1',_E1),('1','E_2',_E2),('1','V_M',_VM),('2','Q_A',_qa),('3','電位の最大値',float(_f(_xm))*V0),
                 ('3','そのときの x',float(_xm)*d),('4','静電エネルギーの変化',_dU)], vals=_sets)
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_tex=[('3 下限',_hi[0]*d,sp.Rational(3,2)*d,1e-4),('3 上限',_hi[-1]*d,3*d,1e-4),
      ('4 電気量（A から出る向き）',-_dQ,sp.Rational(2,3)*C0s*V0,1e-6),('4 外力の仕事',_Wx,sp.Rational(2,3)*C0s*V0**2,1e-6)]
for _m,_c,_a,_t in _tex:                                    # 名前、計算、答え、ずれの範囲
    for _s in _sets: assert _ok(sp.sympify(_c).subs(_s),sp.sympify(_a).subs(_s),_t), _m
assert all(float(_dQ.subs(_s))<0 for _s in _sets)           # A の電気量は減る＝正極へ流れこむ（電池は充電）
# 導線に抵抗 r を入れ、有限の時間 T で動かす数値積分（V0=C0=d=1, q=2, rC0=1）：遅いほど答えに近づき、熱は 1/T で 0 へ
def _move(T):
    def g(t,y):
        X=1+min(t/T,1); vx=(t<T)/T; Q=y[0]; e2=Q/3; e1=e2+2/3
        i=1-(e1*X+e2*(3-X)); return [i,i,2*(e1+e2)/2*vx,i*i]    # A の電気量、電池の仕事、外力の仕事、熱
    y=[1-2/3,0,0,0]
    for a,b in ((0,T),(T,T+40)): y=solve_ivp(g,[a,b],y,method='LSODA',rtol=1e-9,atol=1e-12,max_step=(b-a)/50).y[:,-1]
    return y
_r1,_r2=_move(100),_move(1000)
assert _ok(_r2[1],-2/3,1e-6) and _ok(_r2[2],2/3,2e-3) and _ok(_r1[3]/_r2[3],10,.05) and abs(_r2[1]+_r2[2]-_r2[3])<1e-6
print('PHY-CAP-001：記述の式',len(_tex),'個と一致')
