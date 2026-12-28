# P84-1: 有限質量の原子核をもつボーア模型（換算質量）とHe+ピッカリング系列
import sympy as sp
m,M,Z,e,eps,h,n,r=sp.symbols('m M Z e epsilon_0 h n r',positive=True)
# 重心まわり: 電子半径 r1 = M r/(m+M), 核 r2 = m r/(m+M), 同じ角速度 w
w=sp.symbols('omega',positive=True)
r1=M*r/(m+M); r2=m*r/(m+M)
eq_force=sp.Eq(m*r1*w**2, Z*e**2/(4*sp.pi*eps*r**2))
eq_L=sp.Eq(m*r1**2*w+M*r2**2*w, n*h/(2*sp.pi))
sol=sp.solve([eq_force,eq_L],[r,w],dict=True)[0]
mu=m*M/(m+M)
E=sp.Rational(1,2)*m*(r1*w)**2+sp.Rational(1,2)*M*(r2*w)**2 - Z*e**2/(4*sp.pi*eps*r)
Es=sp.simplify(E.subs(sol))
print('r =',sp.simplify(sol[r]))
print('E =',sp.factor(Es))
print('check vs -mu Z^2 e^4/(8 eps^2 h^2 n^2):',sp.simplify(Es-(-mu*Z**2*e**4/(8*eps**2*h**2*n**2))))
# 数値: x=m/mp, M_He=4mp
lamH=486.13; d=0.199
x=sp.symbols('x',positive=True)
# lamH/lamHe = muHe/muH = (1+x)/(1+x/4)
xs=sp.nsolve((1+x)/(1+x/4)-lamH/(lamH-d),x,5e-4)
print('exact x',xs,'mp/m',1/xs)
print('approx x=(4/3)d/lam',4/3*d/lamH, 1/(4/3*d/lamH))
# 2k->4 (He+) vs k->2 (H): Z^2(1/16-1/(4k^2)) = 1/4-1/k^2
k=sp.symbols('k',positive=True); print(sp.simplify(4*(sp.Rational(1,16)-1/(4*k**2))-(sp.Rational(1,4)-1/k**2)))

# ---- new (4): K_N/K_e, L_N/L_e = m/M ; positronium ----
wv=sol[w]; rv=sol[r]
KN=sp.Rational(1,2)*M*(r2*w)**2; Ke=sp.Rational(1,2)*m*(r1*w)**2
LN=M*r2**2*w; Le=m*r1**2*w
print('K_N/K_e =',sp.simplify(KN/Ke),'  L_N/L_e =',sp.simplify(LN/Le))
print('mu as M->oo:',sp.limit(mu,M,sp.oo))
# positronium: M=m, Z=1
E_ps=Es.subs({M:m,Z:1}); E_inf=sp.limit(Es.subs(Z,1),M,sp.oo)
print('E_Ps/E_H(inf) =',sp.simplify(E_ps/E_inf))
r_ps=sp.simplify(rv.subs({M:m,Z:1}).subs(n,1)); a_inf=sp.limit(rv.subs({Z:1,n:1}),M,sp.oo)
print('r_Ps/a_inf =',sp.simplify(r_ps/a_inf),'  electron circle radius / a_inf =',sp.simplify((r1.subs(r,r_ps).subs(M,m))/a_inf))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
def _cmp(tab):                           # 記述欄の式・数値：名前、計算、答え、値の組
    for nm,c,w,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_)), nm
_rd=lambda x,k: float(f'{float(x):.{k-1}e}')                                    # 有効数字 k 桁に丸める
_vs=[{m:1.3,M:7.1,Z:2,e:.83,eps:.37,h:1.9,n:3,sp.Symbol('mu',positive=True):1.3*7.1/8.4}, {m:.71,M:2.6,Z:3,e:1.21,eps:.58,h:.77,n:2,sp.Symbol('mu',positive=True):.71*2.6/3.31}]
_lam=lambda E_,a,b: 1/(E_.subs(n,a)-E_.subs(n,b))                          # 波長（hc=1）、a→b
_x=sp.Symbol('x',positive=True)
_rat=sp.simplify(_lam(Es.subs({Z:1,M:m/_x}),4,2)/_lam(Es.subs({Z:2,M:4*m/_x}),8,4))   # λ_H/λ_He、x=m/m_p
_xe=sp.nsolve(_rat-486.13/(486.13-.199),_x,5e-4)                           # 近似なし
_xa=(.199/486.13)/sp.diff(1-1/_rat,_x).subs(_x,0)                          # m≪m_p（x の1次）
print('m_p/m 近似なし',1/_xe,' 1次の近似',1/_xa)
assert _rd(1/_xe,3)==_rd(1/_xa,3)
_lr=sp.simplify(_lam(E_ps,3,2)/_lam(E_inf,3,2)); assert all(sp.simplify(_lam(E_ps,a,b)/_lam(E_inf,a,b)-_lr)==0 for a,b in ((2,1),(4,2),(7,3)))
_re=sp.simplify(r1.subs(r,r_ps).subs(M,m)/a_inf)
check(__file__, [('1','r',rv), ('1','E_n',Es), ('3','m_p/m',_rd(1/_xe,3)), ('4','K_N/K_e',KN/Ke), ('4','L_N/L_e',LN/Le), ('4','波長',_lr), ('4','電子の円の半径',_re)], vals=_vs)
_Eh=lambda z,a: sp.simplify(sp.limit(Es.subs({Z:z,n:a}),M,sp.oo)/-sp.limit(Es.subs({Z:1,n:1}),M,sp.oo))   # 原子核が無限に重いとき（水素の |E_1| 単位）
_ks=[{k:3},{k:4},{k:11}]
_tab=[('2 He+ の式',_Eh(2,2*k)-_Eh(2,4),4*(sp.Rational(1,16)-1/(2*k)**2),_ks), ('2 H の式',_Eh(1,k)-_Eh(1,2),sp.Rational(1,4)-1/k**2,_ks), ('2 一致',_Eh(2,2*k)-_Eh(2,4),sp.Rational(1,4)-1/k**2,_ks),
      ('4 mu(M=m)',mu.subs(M,m)/m,sp.Rational(1,2),[{}]), ('4 |E_n| の比',E_ps/E_inf,sp.Rational(1,2),[{}]), ('4 r/a_inf',r_ps/a_inf,2,[{}]), ('4 半径 r/2',r_ps/2/a_inf,1,[{}])]
_cmp(_tab)
assert sp.limit(KN/Ke,M,sp.oo)==0 and sp.limit(LN/Le,M,sp.oo)==0 and sp.limit(mu,M,sp.oo)==m
# He+ の n→4 のうち、水素のどの系列の線とも重ならないのは n が奇数の線だけ（総当たり）
from fractions import Fraction as _F
_H={_F(1,a*a)-_F(1,b*b) for a in range(1,12) for b in range(a+1,200)}
assert all((4*(_F(1,16)-_F(1,q*q)) in _H)==(q%2==0) for q in range(5,200))
print('PHY-NUC-010：答えの式',len(_tab),'個と一致')
