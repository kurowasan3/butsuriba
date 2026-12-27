# PHY-THD-049 ピストン固定と外圧一定での物体との熱平衡（C_V と C_p）と未知の比熱・熱容量の決定
import sympy as sp
n,R,Cv,K,T0,T1,Ta,Tb,Tc,p1,V1=sp.symbols('n R C_v K T0 T1 T_a T_b T_c p1 V1',positive=True)
ta=sp.solve(sp.Eq(n*Cv*(T1-Ta),K*(Ta-T0)),Ta)[0]
# const external pressure p1 = initial gas pressure: U_gas+U_body change = -p1 dV, p1 V = nRT at end
tb=sp.solve(sp.Eq(n*Cv*(Tb-T1)+K*(Tb-T0), -(n*R*Tb-n*R*T1)),Tb)[0]
print('Ta=',sp.simplify(ta),' Tb=',sp.simplify(tb))
A,Bq=sp.symbols('A B',positive=True)
cv=sp.solve(sp.Eq(Cv*A,(Cv+R)*Bq),Cv)[0]; print('Cv=',cv)
num={T0:300,T1:420}
A_=sp.Rational(420-390,390-300); B_=sp.Rational(420-400,400-300)
cvv=cv.subs({A:A_,Bq:B_}); print('Cv/R=',cvv/R,' K/(nR)=',sp.simplify(cvv*A_/R))
# fixed then released: Tc
tc=sp.solve(sp.Eq((n*Cv+K)*(Tc-ta), n*R*(T1-Tc)),Tc)[0]
print('Tc - Tb =',sp.simplify(tc-tb))
vals={Cv:sp.Rational(3,2)*R,K:n*R/2,T0:300,T1:420}
print('numbers Ta,Tb,Tc =',ta.subs(vals),tb.subs(vals),tc.subs(vals))
# work done on gas in exp2: -p1 dV = nR(T1-Tb)
print('W_on (exp2) = nR*',(T1-tb).subs(vals))
# piston speed note: in released case piston moves irreversibly; final at rest assumed

# 登録した答えとの照合
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
def _cmp(tab):                           # 名前、計算、答え、値の組
    for nm,c,w,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_)), nm
_vs=[{n:1.3,R:8.31,Cv:17.3,K:23.,T0:291.,T1:437.},{n:.6,R:8.31,Cv:26.1,K:7.4,T0:263.,T1:389.}]
_cV,_kk=sp.symbols('c k',positive=True)                                 # C_V/R, K/(nR)
_un={n:1,R:1,Cv:_cV,K:_kk,T0:300,T1:420}
_so=sp.solve([sp.numer(sp.together(ta.subs(_un)-390)),sp.numer(sp.together(tb.subs(_un)-400))],[_cV,_kk],dict=True); assert len(_so)==1
_c0,_k0=_so[0][_cV],_so[0][_kk]; _z={n:1,R:1,Cv:_c0,K:_k0,T0:300,T1:420}; _Tb=tb.subs(_z)
_Qb=_k0*(_Tb-300); _dU=_c0*(_Tb-420); _Wo=-(_Tb-420)                      # 物体の熱、内部エネルギーの変化、された仕事 -p1ΔV（nR 単位）
_tab=[('1 T_a',ta,(n*Cv*T1+K*T0)/(n*Cv+K),_vs), ('2 T_b',tb,(n*(Cv+R)*T1+K*T0)/(n*(Cv+R)+K),_vs),
      ('3 C_V/R',_c0,sp.Rational(3,2),[{}]), ('3 K/nR',_k0,sp.Rational(1,2),[{}]),
      ('4 熱',_Qb,50,[{}]), ('4 内部エネルギー',_dU,-30,[{}]), ('4 仕事',_Wo,20,[{}]), ('5 T_c',tc,(n*(Cv+R)*T1+K*T0)/(n*(Cv+R)+K),_vs)]
_cmp(_tab)
assert _dU==_Wo-_Qb and all(tb.subs(_s)>ta.subs(_s) for _s in _vs)         # 収支、T_b>T_a
# 実験3を運動方程式で：ピストン（質量 1、断面積 1）＋粘性、気体と物体の間のゆっくりした熱伝導（nR=1）
from scipy.integrate import solve_ivp
def _rhs(t,y):
    x,v,Tg,Tk=y; pg=Tg/x; q=3*(Tg-Tk); f=2*v
    return [v,pg-1-f,(-pg*v+f*v-q)/1.5,q/.5]                              # 外圧 p1=1、摩擦熱は気体へ
_y=solve_ivp(_rhs,(0,200),[420/100,0,390/100,390/100],rtol=1e-9,atol=1e-11).y[:,-1]    # 温度は 100 K 単位、x=nRT1/p1
assert _ok(_y[2]*100,_Tb,1e-5) and _ok(_y[3]*100,_Tb,1e-5) and _ok(_y[0]*100,_Tb,1e-5)
print('PHY-THD-049：答えの式',len(_tab),'個と一致')
