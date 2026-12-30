# N27-1: two rods in series, Drude-like model (accelerate from rest for tau then stop)
import sympy as sp
e,m,S,l1,l2,n1,n2,t1,t2,V,eps=sp.symbols('e m S l1 l2 n1 n2 tau1 tau2 V epsilon0',positive=True)
E1,E2=sp.symbols('E1 E2',positive=True)
vbar=lambda E,t: e*E*t/(2*m)
sol=sp.solve([e*n1*S*vbar(E1,t1)-e*n2*S*vbar(E2,t2), E1*l1+E2*l2-V],[E1,E2],dict=True)[0]
E1s,E2s=sp.simplify(sol[E1]),sp.simplify(sol[E2]); print('E1',E1s,'E2',E2s)
I=sp.simplify(e*n1*S*vbar(E1s,t1)); print('I',I)
rho=lambda n,t: 2*m/(e**2*n*t)
Rtot=rho(n1,t1)*l1/S+rho(n2,t2)*l2/S
print('I check',sp.simplify(I-V/Rtot))
Q=sp.simplify(eps*S*(E2s-E1s)); print('junction charge',sp.factor(Q))
print('drift ratio v2/v1',sp.simplify(vbar(E2s,t2)/vbar(E1s,t1)))
# heat per unit volume by collisions: n*(1/t)*(1/2)m(eEt/m)^2 ; compare E*j
for (n,t,Ei) in [(n1,t1,E1s),(n2,t2,E2s)]:
    p_coll=n*(1/t)*sp.Rational(1,2)*m*(e*Ei*t/m)**2
    print('heat/vol consistent with E*j:',sp.simplify(p_coll-Ei*I/S))
print('ratio heat/vol 2:1',sp.simplify((E2s*I/S)/(E1s*I/S)))
# numeric example: copper-like rod1, rod2 with n2=n1/2, t2=t1/4  -> rho2=8 rho1
sub={n2:n1/2,t2:t1/4,l2:l1}
print('E2/E1',sp.simplify((E2s/E1s).subs(sub)),'v2/v1',sp.simplify((vbar(E2s,t2)/vbar(E1s,t1)).subs(sub)))
print('Q',sp.simplify(Q.subs(sub)))

# 登録した答えとの照合（電子の運動から電流を出し、電流の連続と電位差の和を解き直す）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_l,_t,_Ek,_tk=sp.symbols('l t E_k tau_k',positive=True); _F1,_F2=sp.symbols('F_1 F_2',real=True)
_vel=lambda F: sp.integrate(e*F/m,(_t,0,_t))                 # 静止から加速した速さ
_mean=lambda F,T: sp.integrate(_vel(F),(_t,0,T))/T          # 0〜τ の時間平均
_j=lambda n,F,T: e*n*_mean(F,T)                             # 電流密度
_s=sp.solve([_j(n1,_F1,t1)-_j(n2,_F2,t2), (_F1+_F2)*_l-V],[_F1,_F2],dict=True); assert len(_s)==1
_a,_b=_s[0][_F1],_s[0][_F2]; _I=S*_j(n1,_a,t1)
_qJ=eps*S*(_b-_a)                                           # J をはさむ面を外向きに貫く電気力線（右の面は +E2、左の面は −E1）
_heat=lambda n,F,T: n*(m*_vel(F).subs(_t,T)**2/2)/T         # 1回の衝突で失うエネルギー × 1秒あたりの回数
_h1,_h2=_heat(n1,_a,t1),_heat(n2,_b,t2)
assert sp.simplify((_h1+_h2)*S*_l-V*_I)==0                  # 発熱の合計＝電池の電力
_rv=_mean(_b,t2)/_mean(_a,t1)
_p4={n2:n1/2,t2:t1/4}; _p5={n2:2*n1,t2:t1/2}
_vals=[{e:1.3,m:.7,S:.45,_l:1.9,V:2.6,n1:1.1,n2:.8,t1:.9,t2:.37,eps:.63,_Ek:1.7,_tk:.52},
       {e:.6,m:1.8,S:2.1,_l:.35,V:.9,n1:.7,n2:2.3,t1:.4,t2:1.6,eps:1.4,_Ek:.31,_tk:2.2}]
check(__file__, [('1','電子の平均の速さ',_mean(_Ek,_tk)),('1','E_1/E_2',_a/_b),('2','E_1',_a),('2','E_2',_b),('2','I',_I),
                 ('4','平均の速さの比',_rv.subs(_p4)),('4','ジュール熱の比',(_h2/_h1).subs(_p4)),('5','平均の速さの比',_rv.subs(_p5))], vals=_vals)
_tex=[('3 Q_J',_qJ,eps*S*V*(n1*t1-n2*t2)/((n1*t1+n2*t2)*_l)), ('4 Q_J',_qJ.subs(_p4),7*eps*S*V/(9*_l))]
for _n,_c,_f in _tex:                                       # 記述欄の式（名前、計算、答え）
    for _v in _vals: assert abs(float(sp.sympify(_f).subs(_v))/float(_c.subs(_v))-1)<1e-9, _n
assert sp.simplify(_qJ.subs(_p5))==0 and sp.simplify((_a-_b).subs(_p5))==0       # (5) 電場が等しく、電荷は 0
assert float(_qJ.subs(_vals[0]))>0>float(_qJ.subs(_vals[1]))                     # n1τ1>n2τ2 なら正、逆なら負
print('PHY-DCC-002：記述の式',len(_tex),'個と一致')
