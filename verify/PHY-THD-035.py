# O20093-1 : 重いピストンで仕切られた鉛直断熱シリンダー内の熱の移動
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
R,T0,V0=1,1,1           # 単位系 R=T0=V0=1
PM=3                    # Mg/S = 3 R T0/V0
TB=1; VA0=1; VB0=3; Vt=4
pB=sp.Rational(TB,VB0); pA=pB+PM; TA=pA*VA0; print('(1) TA=',TA)
u,T=sp.symbols('u T',positive=True)
E0=sp.Rational(3,2)*(TA+TB)+PM*VA0
sol=sp.solve([sp.Eq(T*(1/u-1/(Vt-u)),PM),sp.Eq(3*T+PM*u,E0)],[u,T],dict=True)
print('(2) solutions',sol)
print('average',(TA+TB)/2,' piston drop (S*dx)=',VA0-sp.Rational(2,3),' PE released=',PM*(VA0-sp.Rational(2,3)))
# (3) ピストン固定で温度が等しくなった後: T'=(TA+TB)/2, 圧力差
Tp=(TA+TB)/2; print('fixed: T=',Tp,' pA-pB=',Tp/VA0-Tp/VB0,' vs PM=',PM)
# 手で支えながらゆっくり: 両気体共通温度, 3 dT = -(pA-pB) dVA = -T(1/VA-1/(Vt-VA)) dVA
def f(VA,y): T_=y[0]; return [-T_*(1/VA-1/(Vt-VA))/3]
def ev(VA,y): return y[0]*(1/VA-1/(Vt-VA))-PM
ev.terminal=True
s=solve_ivp(f,(1.0,0.01),[float(Tp)],events=ev,rtol=1e-12,atol=1e-12)
print('hand-lowered final VA=',s.t_events[0][0],' T=',s.y_events[0][0][0],' (< 5/2)')
# 突然放した場合: 減衰振動の数値モデル（ピストン速度に比例する内部散逸→気体へ熱として戻る, 温度は熱伝導で緩和）
m_p=1.0; S=1.0; g=PM*S/m_p
def rhs(t,y):
    x,vx,TA_,TB_=y         # x = VA/S
    VA=S*x; VB=Vt-VA
    pa=TA_/VA; pb=TB_/VB
    damp=2.0*vx            # 散逸力
    F=(pa-pb)*S-m_p*g-damp
    kappa=0.05             # ピストンを通るゆっくりした熱伝導
    q=kappa*(TA_-TB_)
    # 第一法則: 1.5 dT_A = -pa dVA - q + 散逸の半分 ; B も同様
    dTA=(-pa*S*vx - q + 0.5*damp*vx)/1.5
    dTB=( pb*S*vx + q + 0.5*damp*vx)/1.5
    return [vx,F/m_p,dTA,dTB]
y0=[1.0,0.0,float(Tp),float(Tp)]
s2=solve_ivp(rhs,(0,600),y0,rtol=1e-9,atol=1e-11,max_step=0.5)
print('sudden release final VA=',s2.y[0,-1],' TA=',s2.y[2,-1],' TB=',s2.y[3,-1])
y0=[1.0,0.0,float(TA),float(TB)]
s3=solve_ivp(rhs,(0,600),y0,rtol=1e-9,atol=1e-11,max_step=0.5)
print('free from start final VA=',s3.y[0,-1],' TA=',s3.y[2,-1],' TB=',s3.y[3,-1])

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
def _cmp(tab):                           # 名前、計算、答え、値の組
    for nm,c,w,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_)), nm
_R,_T0,_V0,_S,_T,_u=sp.symbols('R T_0 V_0 S T u',positive=True)
_w=3*_R*_T0/_V0                          # Mg/S（問題文の条件）
_pB=_R*_T0/(3*_V0); _TA=sp.simplify((_pB+_w)*_V0/_R)
_Et=sp.Rational(3,2)*_R*(_TA+_T0)+_w*_V0   # 内部エネルギー＋位置エネルギー（A の体積×Mg/S）
def _final(E):                           # つり合い・同じ温度・エネルギー E から T と A の体積
    c=[z for z in sp.solve(sp.numer(sp.together((_R*((E-_w*_u)/(3*_R)))*(1/_u-1/(4*_V0-_u))-_w)),_u) if 0<z.subs(_V0,1)<4 and (E-_w*z).subs({_V0:1,_T0:1,_R:1})>0]     # 体積も温度も正
    assert len(c)==1; return sp.simplify((E-_w*c[0])/(3*_R)), c[0]
_Tf,_uf=_final(_Et)
_Tm=sp.solve(sp.Rational(3,2)*_R*(_TA+_T0-2*_T),_T)[0]                 # ピストン固定
_dp=_R*_Tm/_V0-_R*_Tm/(3*_V0)
_Tl,_ul=_final(3*_R*_Tm+_w*_V0)                                       # 固定をはずして放置
_vs=[{_R:8.31,_T0:287.,_V0:.0137,_S:.021},{_R:8.31,_T0:351.,_V0:.0294,_S:.0083}]
_cmp([('3 下がる距離',(_V0-_uf)/_S,_V0/(3*_S),_vs), ('3 位置エネルギーの減少',_w*(_V0-_uf),_R*_T0,_vs),
      ('4 圧力差',_dp,13*_R*_T0/(9*_V0),_vs)])
for _s in _vs: assert _dp.subs(_s)<_w.subs(_s) and _Tf.subs(_s)>_Tm.subs(_s)   # ピストンは下がる、T_f のほうが高い
check(__file__, [('1','T_A',_TA), ('2','T_f',_Tf), ('2','Aの体積',_uf), ('3','差の大きさ',_Tf-(_TA+_T0)/2),
                 ('4','固定したときの温度',_Tm), ('4','最後の温度',_Tl)], vals=_vs)
# 数値積分（R=T0=V0=1）：放置した場合・はじめから自由な場合は T_f に、手で支えた場合はそれより低くなる
for _z in (s2,s3): assert _ok(_z.y[0,-1],_uf.subs(_V0,1),1e-3) and _ok(_z.y[2,-1],_Tf.subs(_T0,1),1e-3) and _ok(_z.y[3,-1],_Tf.subs(_T0,1),1e-3)
assert float(Tp)<s.y_events[0][0][0]<float(_Tf.subs(_T0,1))-.01
