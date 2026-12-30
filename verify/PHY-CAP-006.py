# N22-1: charge pump with C1, C2 (general), and a "load" capacitor C3 that takes charge each cycle
import sympy as sp
from fractions import Fraction as Fr
C,V0,c1,c2,x=sp.symbols('C V0 c1 c2 x',positive=True)
# recurrence (no load)
xn=sp.symbols('x_n')
xnext=sp.solve(sp.Eq(c1*(x-V0)+c2*x, c1*V0+c2*xn),x)[0]; print('x_{n+1}=',sp.simplify(xnext))
print('fixed point', sp.solve(sp.Eq(xnext.subs(xn,x),x),x))
# simulate exact cycle with fractions
def sim(C1,C2,C3,ncyc,V=Fr(1)):
    Q1=Fr(0);Q2=Fr(0);Wb=Fr(0);Hpump=Fr(0);Hload=Fr(0);Eload=Fr(0);hist=[]
    E=lambda Cc,Q: Q*Q/(2*Cc)
    for n in range(ncyc):
        # left: C1 connected across battery
        dq=C1*V-Q1; Wb+=V*dq; Hpump+= V*dq-(E(C1,C1*V)-E(C1,Q1)); Q1=C1*V
        # right: loop battery + C1 -> C2 ; V0+Q1'/C1 = Q2'/C2 ; Q1'+Q2'=Q1+Q2
        S=Q1+Q2
        Q2n=(V+S/C1)/(1/C1+1/C2); Q1n=S-Q2n
        dq=Q2n-Q2; Wb+=V*dq; Hpump+=V*dq-(E(C1,Q1n)+E(C2,Q2n)-E(C1,Q1)-E(C2,Q2))
        Q1,Q2=Q1n,Q2n; hist.append(Q2/C2)
        if C3:
            Etot=E(C2,Q2); Q2n=Q2*C2/(C2+C3); Q3=Q2*C3/(C2+C3)
            Hload+=Etot-E(C2,Q2n)-E(C3,Q3); Eload+=E(C3,Q3); Q2=Q2n
    return hist,Wb,Hpump,Hload,Eload
h,*_=sim(Fr(1),Fr(1),None,4); print('C1=C2 V_AB:',[str(v) for v in h])
h,*_=sim(Fr(1),Fr(3),None,14); print('C2=3C1:',[float(v) for v in h])
for n,v in enumerate(h,1):
    if v>Fr(19,10): print('first n exceeding 1.9V0:',n); break
print('formula 2(1-(3/4)^n):',[2*(1-0.75**n) for n in (10,11)])
# load case C1=C2=C3=1
h,Wb,Hp,Hl,El=sim(Fr(1),Fr(1),Fr(1),200)
print('steady V_AB just after pump',float(h[-1]))
# per-cycle in steady state: difference of 2 long runs
h2,Wb2,Hp2,Hl2,El2=sim(Fr(1),Fr(1),Fr(1),201)
print('per cycle: Wb',float(Wb2-Wb),'Hpump',float(Hp2-Hp),'Hload(share)',float(Hl2-Hl),'Eload',float(El2-El))
print('expected 4/3, 2/3, 4/9, 2/9')
# symbolic steady state with C3
xs=sp.solve(sp.Eq(x,(2*c1*V0+c2*x*c2/(c2+C))/(c1+c2)),x)[0]; print('steady general', sp.factor(xs))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
import numpy as np
from scipy.integrate import solve_ivp
def _ode(c1v,c2v,c3v,ncyc,V=1.,r=1.):      # 導線の抵抗 r を入れ、操作を1回ずつ微分方程式で追う。戻り値は毎サイクルの (u, 電池の仕事, αβγの熱, E3)
    Q1=Q2=0.; out=[]
    def rel(f,y0,tau):                     # y=(移った電気量, 熱)
        return solve_ivp(lambda t,y:[f(y[0])/r,f(y[0])**2/r],[0,40*tau],y0,method='LSODA',rtol=1e-10,atol=1e-13).y[:,-1]
    for _ in range(ncyc):
        qa,ha=rel(lambda s:V-(Q1+s)/c1v,[0,0],r*c1v); Q1+=qa
        qb,hb=rel(lambda s:V+(Q1-s)/c1v-(Q2+s)/c2v,[0,0],r*c1v*c2v/(c1v+c2v)); Q1-=qb; Q2+=qb; u=Q2/c2v; hg=E3=0.
        if c3v:
            qg,hg=rel(lambda s:(Q2-s)/c2v-s/c3v,[0,0],r*c2v*c3v/(c2v+c3v)); Q2-=qg; E3=qg**2/2/c3v
        out.append((u,V*(qa+qb),(ha,hb,hg),E3))
    return out
_o1=_ode(1.,3.,None,13); _h1,*_=sim(Fr(1),Fr(3),None,13)
assert all(abs(o[0]-float(b))<1e-8 for o,b in zip(_o1,_h1))                 # 1回ずつの電気量保存の計算と、微分方程式が一致
_first=[i for i,o in enumerate(_o1,1) if o[0]>1.9]; assert _first==list(range(_first[0],14))    # 初めて超えた後は下がらない
assert 10<1.3005/.1265<1.3015/.1235<11                                      # 対数の値の丸めによらず 11
for _a,_b in ((.37,1.9),(2.6,.41),(1.,7.3)):                                # (3) 容量によらず同じ値に近づく。電荷の移動は 0 へ
    _nn=int(30/np.log((_a+_b)/_b))+1; _h=sim(Fr(_a),Fr(_b),None,min(_nn,250))[0]; assert abs(float(_h[-1])-2)<1e-9
_V,_W,_H,_E3=_ode(1.,1.,1.,18)[-1]
assert abs(_W-_E3-sum(_H))<1e-7                                             # 電池の仕事＝C3 のエネルギー＋熱（熱は RI² の積分）
_ok=lambda a,b: abs(a-b)<=1e-6*abs(b)
_tex=[('解説 熱α',_H[0],2/9),('解説 熱β',_H[1],4/9),('解説 熱γ',_H[2],4/9),('解説 負荷の割合',_E3/_W,1/6)]
for _m,_c,_f in _tex: assert _ok(_c,_f), _m                                 # 名前、計算、答え
check(__file__, [('1','u_n',lambda s:float(sim(Fr(1),Fr(3),None,s['n'])[0][-1])*s['V_0']),('2',1,_first[0]),('3','値',lambda s:float(_h[-1])*s['V_0']),
                 ('4','V_∞',lambda s:_V*s['V_0']),('5','W',lambda s:_W*s['C']*s['V_0']**2),('5','E_3',lambda s:_E3*s['C']*s['V_0']**2),
                 ('5','ジュール熱',lambda s:sum(_H)*s['C']*s['V_0']**2)],
      vals=[{'n':4,'V_0':1.7,'C':.63},{'n':9,'V_0':.83,'C':2.9}])
print('PHY-CAP-006：解説の内訳',len(_tex),'個と一致')
