# PHY-THD-052 検証: タンク付きシリンダーの熱機関（等圧での混合は効率を下げない）
import sympy as sp
b,k=sp.symbols('beta k',positive=True)
P0,V0,T0,R=sp.symbols('P0 V0 T0 R',positive=True)
n=P0*V0/(R*T0)
s=b**sp.Rational(3,5)
# A->B 定積加熱
Qin=sp.Rational(3,2)*n*R*(b*T0-T0)
# B->C 断熱膨張 P: bP0->P0
VC=V0*b**sp.Rational(3,5); TC=T0*VC/V0
WBC=(b*P0*V0-P0*VC)/sp.Rational(2,3)
# C->D 混合（体積固定、断熱）: 内部エネルギー保存
TD=sp.symbols('TD')
TDs=sp.solve(sp.Eq(sp.Rational(3,2)*R*(n*TC+k*n*T0),sp.Rational(3,2)*R*(1+k)*n*TD),TD)[0]
PD=(1+k)*n*R*TDs/(VC+k*V0)
print('TD/T0=',sp.simplify(TDs/T0),' PD/P0=',sp.simplify(PD/P0))
ncylD=P0*VC/(R*TDs)
print('moved tank->cyl /n =',sp.simplify((ncylD-n)/n))
# D->A 定圧冷却（全体）
Qout=sp.Rational(5,2)*(1+k)*n*R*(TDs-T0)
WDA=P0*((1+k)*V0-(VC+k*V0))
W=sp.simplify(WBC+WDA)
print('Qout=',sp.simplify(Qout),'  Qin-Qout-W=',sp.simplify(Qin-Qout-W))
eta=sp.simplify(1-Qout/Qin); print('eta=',eta,' eta(b=32)=',eta.subs(b,32))
# 変形: B でコックを開く（圧力が異なる混合）→ 全体の断熱膨張 → 定圧冷却
Pm=(b+k)/(1+k)*P0
Tm=sp.solve(sp.Eq(b*T0+k*T0,(1+k)*sp.Symbol('Tm')),sp.Symbol('Tm'))[0]
print('Pm check (PV=nRT):',sp.simplify(Pm*(1+k)*V0-(1+k)*n*R*Tm))
Vf=(1+k)*V0*(Pm/P0)**sp.Rational(3,5)
Qout2=sp.Rational(5,2)*P0*(Vf-(1+k)*V0)
eta2=1-Qout2/Qin
f=sp.lambdify((b,k),eta2); g=sp.lambdify((b,),eta)
for bb in [32,243,10]:
    print(bb,[ (kk,round(f(bb,kk),5)) for kk in [1e-9,0.5,1,3,100,1e6]],' eta=',g(bb))
print('limit k->oo:',sp.limit(eta2.subs(b,32),k,sp.oo),' k->0:',sp.simplify(sp.limit(eta2,k,0)-eta))
# 別解: エンタルピー H=5/2 PV の保存（等圧混合）で Qout 確認
print('Qout via enthalpy:',sp.simplify(sp.Rational(5,2)*P0*(VC+k*V0)-sp.Rational(5,2)*P0*(1+k)*V0 - Qout))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
def _cmp(tab):                           # 名前、計算、答え、値の組
    for nm,c,w,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_)), nm
_vs=[{b:sp.Rational(37,10),k:sp.Rational(13,10),P0:1.7,V0:.6,T0:291.,R:8.31},{b:sp.Rational(91,10),k:sp.Rational(3,10),P0:.8,V0:2.3,T0:317.,R:8.31}]
_s5=b**sp.Rational(3,5); _x=sp.Symbol('x',positive=True)
_Tmx=sp.solve(sp.Eq(n*b*T0+k*n*T0,(1+k)*n*_x),_x)[0]; _Pm=(1+k)*n*R*_Tmx/((1+k)*V0)       # 混合：内部エネルギーの和が不変、状態方程式
_Vf=(1+k)*V0*(_Pm/P0)**sp.Rational(3,5); _Tf=P0*_Vf/((1+k)*n*R)                       # 全体の断熱膨張
_Qo=sp.Rational(3,2)*(1+k)*n*R*(_Tf-T0)+P0*(_Vf-(1+k)*V0); _et=1-_Qo/Qin             # 定圧冷却の放熱＝内部エネルギーの減少＋された仕事
_W5=sp.Rational(3,2)*(_Pm*(1+k)*V0-P0*_Vf)-P0*(_Vf-(1+k)*V0)                          # 断熱膨張の仕事－冷却中にされた仕事
_VCn=lambda s: s[V0]*float(s[b])**.6
check(__file__, [('2','P_D',PD), ('3','Q_in',Qin), ('5',"P_D'",_Pm), ('5',"k→∞ での η'",lambda s: sp.limit(_et.subs({P0:1,V0:1,T0:1,R:1}).subs(b,s[b]),k,sp.oo))], vals=_vs)
_mv=k*n-P0*k*V0/(R*TDs)                                                              # タンクから出ていった物質量
_cmp([('1 V_C',VC,_s5*V0,_vs), ('1 T_C',P0*VC/(n*R),_s5*T0,_vs), ('2 T_D',TDs,(_s5+k)/(1+k)*T0,_vs), ('2 移動した量',_mv,k*(_s5-1)/(_s5+k)*n,_vs),
      ('2 移動した量（シリンダー側）',ncylD-n,k*(_s5-1)/(_s5+k)*n,_vs), ('3 Q_out',Qout,sp.Rational(5,2)*(_s5-1)*P0*V0,_vs),
      ('3 η',(WBC+WDA)/Qin,1-5*(_s5-1)/(3*(b-1)),_vs), ("5 η'",_et,1-5*(1+k)/(3*(b-1))*(((b+k)/(1+k))**sp.Rational(3,5)-1),_vs),
      ("5 η'（仕事から）",_W5/Qin,1-5*(1+k)/(3*(b-1))*(((b+k)/(1+k))**sp.Rational(3,5)-1),_vs), ("5 k→0",_et.subs(k,0),1-5*(_s5-1)/(3*(b-1)),_vs)])
assert all(_mv.subs(_s)>0 for _s in _vs)                                             # 向きはタンク→シリンダー
from scipy.integrate import quad
for _s in _vs:                                                                       # 断熱膨張の仕事を数値積分
    _c={_q:float(_w) for _q,_w in _s.items()}; _w=quad(lambda V:_c[b]*_c[P0]*(_c[V0]/V)**(5/3),_c[V0],float(VC.subs(_s)))[0]
    assert _ok(_w,WBC.subs(_s)); _e=[float(_et.subs({**_s,k:_q})) for _q in (.01,.3,1,5,50,1000)]
    assert _e==sorted(_e,reverse=True) and _e[0]<float(eta.subs(_s)) and 0<_e[-1]<.01                # k が大きいほど下がり 0 に近づく
