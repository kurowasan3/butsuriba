# P88-1: 原子の質量と原子核の質量の換算（β-, β+, EC）と完全電離による崩壊の入れ替わり
import sympy as sp
# 記号で条件を変換: 原子質量 Ma(Z)=MN(Z)+Z me (束縛無視)
MN0,MN1,MNm,me=sp.symbols('M_N(Z) M_N(Z+1) M_N(Z-1) m_e')
Z=sp.symbols('Z')
Ma=lambda MN,z: MN+z*me
# β-: MN(Z) > MN(Z+1)+me  → Ma(Z)-Ma(Z+1) = MN0-MN1-me
print('beta- :',sp.simplify(Ma(MN0,Z)-Ma(MN1,Z+1)-(MN0-MN1-me)))
# β+: MN(Z) > MN(Z-1)+me → Ma(Z)-Ma(Z-1)-2me = MN0-MNm-me
print('beta+ :',sp.simplify(Ma(MN0,Z)-Ma(MNm,Z-1)-2*me-(MN0-MNm-me)))
# EC: MN(Z)+me > MN(Z-1) → Ma(Z)-Ma(Z-1)
print('EC    :',sp.simplify(Ma(MN0,Z)-Ma(MNm,Z-1)-(MN0+me-MNm)))
u=931.5; mec2=0.511
Ni,Cu,Zn=63.92797,63.92976,63.92914
print('Cu->Zn beta- Q',(Cu-Zn)*u)
print('Cu->Ni Q_EC',(Cu-Ni)*u,' beta+ Kmax',(Cu-Ni)*u-2*mec2)
Be,Li=7.01693,7.01600
print('Be->Li Q_EC',(Be-Li)*u,' beta+?',(Be-Li)*u-2*mec2)
# 163Dy/Ho (keV)
dMa=-2.83   # Ma(Dy)-Ma(Ho) c^2
dB=12.3     # Btot(Ho)-Btot(Dy)
# 中性原子: Ma = MN + Z me - Btot/c^2 → MN(Dy)-MN(Ho)-me = Ma(Dy)-Ma(Ho) + (Btot(Dy)-Btot(Ho))
q_cont=dMa-dB; print('bare Dy beta- to continuum Q',q_cont)
BK=13.6e-3*67**2; print('BK(Ho66+) Bohr',BK)
print('bound-state Q',q_cont+BK)
# 中性 Ho の EC: Q = Ma(Ho)-Ma(Dy) = 2.83 keV > 0, 完全電離 Ho67+ は EC 不可
# 検算: 別の帳簿（裸の原子核のエネルギー収支を直接）
MN_Dy_minus_MN_Ho = dMa + (0) - (-dB)  # placeholder
# 直接: MN(Dy)=Ma(Dy)-66me+B(Dy); MN(Ho)=Ma(Ho)-67me+B(Ho)
# MN(Dy)-MN(Ho)-me = (Ma(Dy)-Ma(Ho)) + (B(Dy)-B(Ho)) = dMa - dB
print('direct',dMa-dB)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
def _cmp(tab):                           # 記述欄の式・数値：名前、計算、答え、値の組
    for nm,c,w,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_)), nm
_rd=lambda x,k: float(f'{float(x):.{k-1}e}')                                    # 有効数字 k 桁に丸める
# 原子核の質量で書いたエネルギーの収支（崩壊前 − 崩壊後、c=1）を、M_N(Z)=M_a(Z)-Z m_e で原子の質量に直す
_M0,_Mp,_Mm=sp.symbols('M_a0 M_ap M_am'); _N={MN0:_M0-Z*me,MN1:_Mp-(Z+1)*me,MNm:_Mm-(Z-1)*me}
_qm=sp.expand((MN0-MN1-me).subs(_N)); _qp=sp.expand((MN0-MNm-me).subs(_N)); _qc=sp.expand((MN0+me-MNm).subs(_N))
_Qm=_qm.subs({_M0:Cu,_Mp:Zn})*931.5; _Qp=float(_qp.subs({_M0:Cu*931.5,_Mm:Ni*931.5,me:.511})); _Qc=_qc.subs({_M0:Cu,_Mm:Ni})*931.5
print('64Cu：β- ',_Qm,' β+ ',_Qp,' 電子捕獲',_Qc,'（MeV）')
assert _Qm>0 and _Qp>0 and _Qc>0                                           # 3種類とも起こりうる
check(__file__, [('2','電子の最大値',_rd(_Qm,2)), ('2','陽電子の最大値',_rd(_Qp,2))])
_vs=[{_M0:7.31,_Mp:7.13,_Mm:5.9,me:.21,Z:4},{_M0:3.3,_Mp:4.7,_Mm:3.1,me:.37,Z:11}]
_qBe=float(_qp.subs({_M0:.866,_Mm:0,me:.511})); _cBe=float(_qc.subs({_M0:.866,_Mm:0}))
# (4) 束縛エネルギーも入れる（keV）：M_N(Z)=M_a(Z)-Z m_e+B(Z)
_B6,_B7=sp.symbols('B66 B67'); _Q4=sp.expand((_M0-66*me+_B6)-(_Mp-67*me+_B7)-me).subs({_M0:-2.83,_Mp:0}).subs(_B7,_B6+12.3)
_Qb=_Q4+13.6e-3*67**2; print('Dy66+：自由な電子',_Q4,' K 殻に束縛',_Qb,'（keV）  途中で -15.1 と丸めると',-15.1+13.6e-3*67**2)
_tab=[('1 β-',_qm,_M0-_Mp,_vs), ('1 β+',_qp,_M0-(_Mm+2*me),_vs), ('1 電子捕獲',_qc,_M0-_Mm,_vs), ('3 2m_e c^2',_cBe-_qBe,1.022,[{}]),
      ('4 (i) 式',_Q4,-2.83-12.3,[{}]), ('4 (i) Q',_rd(_Q4,3),-15.1,[{}]), ('4 (ii)',_rd(_Qb,2),46,[{}])]
_cmp(_tab)
assert _cBe>0 and _qBe<0                                                   # 中性の Be：電子捕獲だけ。Be4+ も β+ はできない（原子核の質量差は同じ）
assert _Q4<0<_Qb and _rd(-15.1+13.6e-3*67**2,2)==46
print('PHY-NUC-013：答えの式',len(_tab),'個と一致')
