# P32-1 有限熱容量の2物体間で働くカルノー機関
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
n,R,Cv,TH,TL,V1,V2=sp.symbols('n R C_V T_H T_L V1 V2',positive=True)
g1=R/Cv  # gamma-1
V3=V2*(TH/TL)**(1/g1); V4=V1*(TH/TL)**(1/g1)
QH=n*R*TH*sp.log(V2/V1); QL=n*R*TL*sp.log(V3/V4)
print('QL/QH=',sp.simplify(sp.expand_log(QL/QH,force=True)))
# finite bodies: C each, TA0=4T0, TB0=T0. dQA=-C dTA, dQB=C dTB, dQB/dQA=TB/TA
C,T0=1.0,1.0
f=lambda t,y:[-1.0, (y[1]/y[0])]   # parameter: dTA=-ds, dTB = (TB/TA) ds
ev=lambda t,y:y[0]-y[1]; ev.terminal=True
s=solve_ivp(f,[0,10],[4.0,1.0],events=ev,rtol=1e-10,atol=1e-12,dense_output=True)
TA,TB=s.y[0,-1],s.y[1,-1]; print('final TA,TB=',TA,TB)
W=C*(4-TA)-C*(TB-1); print('W/(C T0)=',W,'  eff overall=',W/(C*(4-TA)))
# stop when TA=3
s2=solve_ivp(f,[0,1],[4.0,1.0],rtol=1e-10,atol=1e-12)
print('TA=3 -> TB=',s2.y[1,-1],' W=',(4-3)-(s2.y[1,-1]-1))
# direct contact
print('direct contact final', (4+1)/2)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_C,_T0,_q=sp.symbols('C T_0 _q',positive=True)
_vals=[{_C:37.1,_T0:293,n:.7,R:8.31,Cv:20.9,TH:613,TL:287,V1:.013,V2:.037}, {_C:512,_T0:317,n:1.9,R:8.31,Cv:12.3,TH:441,TL:319,V1:.21,V2:.33}]
_tb3=s2.y[1,-1]; assert _ok(s2.y[0,-1],3) and _ok(TA,TB)
_dir=sp.solve(sp.Eq(_C*(4*_T0-_q),_C*(_q-_T0)),_q)[0]       # 直接接触：A が失う熱＝B が得る熱
check(__file__, [('2','T_f',TA*_T0), ('3','W',W*_C*_T0), ('3','η',W/(C*(4-TA))), ('4','Bの温度',_tb3*_T0),
                 ('4','仕事',((4-3)-(_tb3-1))*_C*_T0), ('5','最終温度',_dir)], vals=_vals)
_tex=[('1 Q_L/Q_H',QL/QH,TL/TH), ('3 最初の効率',1-(QL/QH).subs({TH:4*_T0,TL:_T0}),sp.Rational(3,4)), ('5 残るエネルギーの差',2*_C*(_dir-TA*_T0),_C*_T0)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
assert W/(C*(4-TA))<float(_tex[1][2]) and all(TA*_s[_T0]<float(_dir.subs(_s)) for _s in _vals)      # η は最初の効率より小さく、T_f は直接接触より低い
