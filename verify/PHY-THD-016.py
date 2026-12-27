# P35-1 ブレーキ（摩擦）付きピストンの加熱・冷却サイクルとヒステリシス
import sympy as sp
n,R,S,h,m,g,p0,F=sp.symbols('n R S h m g p0 F',positive=True)
p1=p0+m*g/S; pa=p0+(m*g+F)/S; pb=p0+(m*g-F)/S
T=lambda P,V: P*V/(n*R)
V0=S*h
T1=T(p1,V0); Ta=T(pa,V0); Tb=T(pb,2*V0)
Cv=sp.Rational(3,2)*R; Cp=sp.Rational(5,2)*R
Q1=sp.simplify(n*Cv*(Ta-T1)); print('Ta=',sp.simplify(Ta),' Q1=',Q1)
Q2=sp.simplify(n*Cp*(T(pa,2*V0)-Ta)); print('Q2=',sp.expand(Q2))
Wgas=pa*V0; print('W gas=',sp.expand(Wgas),' = atm p0Sh + mgh + Fh')
# energy check with first law on 2nd stage
print('Q2-dU-W=',sp.simplify(Q2-n*Cv*(T(pa,2*V0)-Ta)-Wgas))
Q3=sp.simplify(n*Cv*(T(pa,2*V0)-Tb)); print('Tb=',sp.simplify(Tb),' Q3(out)=',Q3)
Q4=sp.simplify(n*Cp*(Tb-T(pb,V0))); print('Q4(out)=',sp.expand(Q4))
Q5=sp.simplify(n*Cv*(T1-T(pb,V0))); print('Q5(in)=',Q5)
net=sp.simplify(Q1+Q2+Q5-Q3-Q4); print('net heat in =',net)
# net work by gas = enclosed area
print('area=',sp.simplify((pa-pb)*V0))
# (4) determine F from Ta,Tb
Tas,Tbs=sp.symbols('T_a T_b',positive=True)
sol=sp.solve([sp.Eq(Ta,Tas),sp.Eq(Tb,Tbs)],[F,p0],dict=True)[0]; print('F=',sp.simplify(sol[F]),' p0S+mg=',sp.simplify(sol[p0]*S+m*g))
# physical: pb>0 requires F<p0S+mg

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{n:.37,R:8.31,S:.0113,h:.23,m:7.3,g:9.81,p0:1.013e5,F:213,Tas:391,Tbs:607}, {n:.081,R:8.31,S:.0047,h:.41,m:3.1,g:9.79,p0:9.6e4,F:97,Tas:413,Tbs:533}]
assert all(_s[F]<_s[p0]*_s[S]+_s[m]*_s[g] for _s in _vals)
_up=sp.expand(Wgas-(p0*S*h+m*g*h)); _dn=sp.expand((p0*S*h+m*g*h)-pb*V0)      # 摩擦熱＝気体の仕事 − 大気と重力に対する仕事（上り・下り）
check(__file__, [('1','T_a',Ta), ('1','Q_1',Q1), ('2','摩擦熱',_up), ('3','T_b',Tb), ('3','放出した熱量',Q3), ('4','正味の熱量',net), ('5','F',sol[F])], vals=_vals)
_tex=[('2 Q_2',Q2,sp.Rational(5,2)*(p0*S+m*g+F)*h)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
assert sp.simplify(net-_up-_dn)==0                          # (4) 正味の熱量はすべて摩擦熱
