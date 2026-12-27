# O20223-1: 3部屋シリンダー（断熱・自由ピストン）での加熱の順序
import sympy as sp
g,V0,T0,R,Cv=sp.symbols('gamma V0 T0 R C_V',positive=True)
p0=R*T0/V0
# (1) Aのみ加熱, V_A=2V0
v=sp.symbols('v',positive=True)
sol=sp.solve(sp.Eq(2*V0+2*v,3*V0),v)[0]
p1=p0*(V0/sol)**g
TB1=p1*sol/R; TA1=p1*2*V0/R
QA1=sp.simplify(Cv*(TA1+2*TB1-3*T0))
print('(1) V_B=',sol,' T_B=',sp.simplify(TB1),' Q_A=',sp.simplify(QA1/(Cv*T0)))
# 最終状態 6:1:2
VB=V0/3; pf=p0*(V0/VB)**g
TB=sp.simplify(pf*VB/R); TA=6*TB; TC=2*TB
Q=sp.simplify(Cv*(TA+TB+TC-3*T0)); print('Q total/CvT0=',sp.simplify(Q/(Cv*T0)))
# Route I: Aを先に（第2段階でA,Bの比6:1保存）, 第1段階終わり B=C=v, A=6v
vI=sp.solve(sp.Eq(6*v+2*v,3*V0),v)[0]; pI=p0*(V0/vI)**g
UI=Cv*(pI*(6*vI+2*vI)/R)  # 全内部エネルギー
QA_I=sp.simplify(UI-3*Cv*T0); QC_I=sp.simplify(Q-QA_I)
# Route II: Cを先に（第2段階でB,Cの比1:2保存）, 第1段階終わり A=B=u, C=2u
uII=sp.solve(sp.Eq(4*v,3*V0),v)[0]; pII=p0*(V0/uII)**g
UII=Cv*(pII*4*uII/R)
QC_II=sp.simplify(UII-3*Cv*T0); QA_II=sp.simplify(Q-QC_II)
print('stage1 I: V_A=',6*vI,' II: V_C=',2*uII)
print('QA_I/CvT0=',sp.simplify(QA_I/(Cv*T0)),' QA_II/CvT0=',sp.simplify(QA_II/(Cv*T0)))
num={g:sp.Rational(5,3),Cv:sp.Rational(3,2)*R}
for name,e in [('QA_I',QA_I),('QA_II',QA_II),('QC_I',QC_I),('QC_II',QC_II),('Q',Q)]:
    print(name,'/RT0=',sp.N((e/(R*T0)).subs(num),4))
# 整合性チェック: route Iの第2段階でA,Bが断熱(pV^g一定)になっているか
VAf=2*V0  # 6/9*3V0
print('check A adiabat I:',sp.simplify((pI*(6*vI)**g - pf*VAf**g)))
print('check C adiabat II:',sp.simplify((pII*(2*uII)**g - pf*(2*VB)**g)))
print('check B adiabat:',sp.simplify(pI*vI**g-p0*V0**g), sp.simplify(pII*uII**g-p0*V0**g))
# 独立検証：数値で微小ステップの準静的加熱をシミュレート（A加熱→C加熱）
import numpy as np
from scipy.optimize import brentq
gam=5/3; Rn=1.0; T0n=1.0; V0n=1.0; Cvn=1.5
K=[1.0,1.0,1.0]  # pV^g 不変量 (p0=1, V0=1)
def state(K):
    # 共通圧力 p: sum (K_i/p)^(1/g) = 3
    f=lambda p: sum((k/p)**(1/gam) for k in K)-3
    p=brentq(f,1e-6,1e6); V=[(k/p)**(1/gam) for k in K]; return p,V
def U(K):
    p,V=state(K); return Cvn*p*sum(V)/Rn
def heat_route(order):
    K=[1.0,1.0,1.0]; Qs={0:0.0,2:0.0}
    # 目標: 最終K
    pf=3**gam; Kf=[pf*2**gam, pf*(1/3)**gam, pf*(2/3)**gam]
    for i in order:
        N=4000; k0=K[i]
        for j in range(N):
            Kold=list(K); K[i]=k0+(Kf[i]-k0)*(j+1)/N
            # dQ = dU (外部への仕事なし)
            Qs[i]+=U(K)-U(Kold)
    return Qs, state(K)
print('num route I (A then C):',heat_route([0,2]))
print('num route II (C then A):',heat_route([2,0]))
# 別法: 部屋Aだけを系にとり Q_A = ΔU_A + ∫p dV_A を数値積分
def QA_by_work(order):
    K=[1.0,1.0,1.0]; pf=3**gam; Kf=[pf*2**gam, pf*(1/3)**gam, pf*(2/3)**gam]
    QA=0.0
    for i in order:
        N=4000; k0=K[i]
        for j in range(N):
            p0_,V0_=state(K); K[i]=k0+(Kf[i]-k0)*(j+1)/N; p1_,V1_=state(K)
            dUA=Cvn*(p1_*V1_[0]-p0_*V0_[0])/Rn; W=0.5*(p0_+p1_)*(V1_[0]-V0_[0])
            QA+=dUA+W
    return QA
print('QA by work: route I',QA_by_work([0,2]),' route II',QA_by_work([2,0]))
# (4) dQ = C_V T d(pV^g)/(pV^g) の記号検証
p,V,dp,dV=sp.symbols('p V dp dV',positive=True)
dQ=(Cv/R)*(V*dp+p*dV)+p*dV
Kexpr=p*V**g
dK=sp.diff(Kexpr,p)*dp+sp.diff(Kexpr,V)*dV
print('dQ - Cv*T*dK/K =',sp.simplify(dQ-Cv*(p*V/R)*dK/Kexpr).subs(g,(Cv+R)/Cv).simplify())

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
def _cmp(tab):                           # 名前、計算、答え、値の組
    for nm,c,w,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_)), nm
_vs=[{g:_z,R:8.31,Cv:8.31/(_z-1),T0:_t,V0:_v} for _z,_t,_v in ((1.37,291.,.013),(1.61,337.,.027))]    # C_V=R/(γ-1)
_r3=lambda e: float(f'{float((e/(R*T0)).subs(num).subs({R:1,T0:1})):.3g}')          # 有効数字3桁
check(__file__, [('1','V_B',sol), ('1','T_B',TB1), ('2','経路I',6*vI), ('2','経路II',2*uII), ('3','T_F',TB),
                 ('5','経路Iの熱量',QA_I), ('5','経路IIの熱量',QA_II), ('5','経路I（RT_0の何倍か）',_r3(QA_I)), ('5','経路II（RT_0の何倍か）',_r3(QA_II))], vals=_vs)
_cmp([('1 Q_1',QA1,3*(2**g-1)*Cv*T0,_vs), ('3 Q',Q,3*(3**g-1)*Cv*T0,_vs),
      # (4) 第一法則 dQ=C_V dT+p dV と C_V T dK/K（γ=1+R/C_V）
      ('4 ΔQ',dQ,Cv*(p*V/R)*dK/Kexpr,[{**_s,p:1.7,V:.6,dp:_a,dV:_b} for _s in _vs for _a,_b in ((.013,.021),(.031,.008))])])
# 数値計算（単原子分子、p0=V0=T0=1）：第1段階の終わりの体積、加えた熱量
_pf=3**gam; _KA,_KC=_pf*2**gam,_pf*(2/3)**gam
assert _ok(state([_KA,1,1])[1][0],6*vI/V0) and _ok(state([1,1,_KC])[1][2],2*uII/V0)
_VF=state([_KA,1,_KC])[1]; assert _ok(_VF[0]/_VF[1],6) and _ok(_VF[2]/_VF[1],2)
_n1={R:1,T0:1,V0:1}; _e=lambda x: float(x.subs(num).subs(_n1))
for _o,_a,_c in (([0,2],QA_I,QC_I),([2,0],QA_II,QC_II)):
    _q=heat_route(_o)[0]; assert _ok(_q[0],_e(_a),1e-5) and _ok(_q[2],_e(_c),1e-5) and _ok(QA_by_work(_o),_e(_a),1e-5) and _q[0]>0 and _q[2]>0
assert _e(QA_II)>_e(QA_I) and all(QA_II.subs(_s)>QA_I.subs(_s) for _s in _vs)
