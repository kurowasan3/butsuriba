# O20183-1 Bohr model with additional attractive force beta/r^3
import sympy as sp
m,k,e,h,beta,r,v,n,eps=sp.symbols('m k e h beta r v n epsilon',positive=True)
# circular motion + quantization
sol=sp.solve([sp.Eq(m*v**2/r,k*e**2/r**2+beta/r**3),sp.Eq(m*v*r,n*h/(2*sp.pi))],[r,v],dict=True)
rn=[s[r] for s in sol if s[r].is_positive!=False][0]; print("r_n=",sp.simplify(rn))
a0=h**2/(4*sp.pi**2*m*k*e**2); E0=2*sp.pi**2*m*k**2*e**4/h**2
epsdef=4*sp.pi**2*m*beta/h**2
print("check r_n=a0(n^2-eps):",sp.simplify(rn-a0*(n**2-epsdef)))
# potential of beta/r^3 attraction: U=-beta/(2r^2); energy
U=-k*e**2/r-beta/(2*r**2)
vn=n*h/(2*sp.pi*m*rn)
En=sp.simplify(sp.Rational(1,2)*m*vn**2+U.subs(r,rn)); print("E_n=",En)
print("check E_n=-E0/(n^2-eps):",sp.simplify(En+E0/(n**2-epsdef)))
print("check E=-ke^2/(2r):",sp.simplify(En+k*e**2/(2*rn)))
# force from U
print("F=-dU/dr :",sp.simplify(-sp.diff(-beta/(2*r**2),r)))
# line ratio lambda(3->2)/lambda(2->1)
x=sp.symbols('x')
E=lambda N:-1/(N**2-x)
rho=(E(2)-E(1))/(E(3)-E(2))
ser=sp.series(rho,x,0,2).removeO(); print("rho series:",sp.simplify(ser), " c=",sp.simplify(sp.diff(rho,x).subs(x,0)/rho.subs(x,0)))
# relative shifts of each line
for (a,b) in [(2,1),(3,2),(3,1),(4,3)]:
    dE=E(a)-E(b); print(f"{a}->{b} relative change of dE: ",sp.simplify(sp.diff(dE,x).subs(x,0)/dE.subs(x,0)))
# order of magnitude used in the new (5) remarks: beta=G'Mm, G'=G R ; eps = 4pi^2 m G R M m / h^2
G=6.67e-11; M=1.67e-27; me=9.11e-31; hh=6.63e-34; R=2e-4
epsn=4*3.1416**2*G*R*M*me**2/hh**2; print("eps numeric (R=2e-4):",epsn)
# critical beta
print("beta_c=",sp.solve(sp.Eq(epsdef,1),beta))
# numeric check of ratio with eps=1e-3
ep=1e-3
Ev=lambda N:-1/(N**2-ep)
rho_ex=(Ev(2)-Ev(1))/(Ev(3)-Ev(2)); print("rho exact",rho_ex," approx",27/5*(1+8/9*ep))
print("eps with given rounded constants:",4*3.14159**2*6.7e-11*2.0e-4*1.7e-27*(9.1e-31)**2/(6.6e-34)**2)

# ---- new (5): eps as force ratio, factorization, detection condition ----
print("eps = beta/(required centripetal force * r^3) at n=1:",sp.simplify(epsdef-beta/(h**2/(4*sp.pi**2*m))))
Gs,Ms,Rs,eta=sp.symbols('G M R eta',positive=True)
eps_h=epsdef.subs(beta,Gs*Rs*Ms*m)
print("eps - (GMm/ke^2)(R/a0) =",sp.simplify(eps_h-(Gs*Ms*m/(k*e**2))*(Rs/a0)))
Rcond=sp.solve(sp.Eq(sp.Rational(8,9)*eps_h,eta),Rs)[0]
print("R threshold - 9eta/8 * ke^2/(GMm) * a0 =",sp.simplify(Rcond-sp.Rational(9,8)*eta*k*e**2/(Gs*Ms*m)*a0))
ke2=8.99e9*(1.602e-19)**2; ratio=G*M*me/ke2; a0n=5.29e-11
print("GMm/ke^2 =",ratio,"  R needed for eta=1e-10 [in a0]:",9/8*1e-10/ratio)
print("check eps(R=2e-4) via factorization:",ratio*R/a0n)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_a,_E=sp.symbols('a_0 E_0',positive=True)
def _set(mv,kv,ev,hv,nv,epv,rv):         # ε を決めて β を逆算。a_0, E_0 は問題文の定義から
    _b={m:mv,k:kv,e:ev,h:hv,n:nv,r:rv,eps:epv}; _b[beta]=float((eps*h**2/(4*sp.pi**2*m)).subs(_b))
    return {**_b,_a:float(a0.subs(_b)),_E:float(E0.subs(_b))}
_vals=[_set(1.3,.8,.7,2.9,2,.37,1.6), _set(.6,2.1,1.2,4.7,3,.81,.45)]
_U=-sp.integrate(beta/x**3,(x,r,sp.oo))                      # 引力に逆らって無限遠まで運ぶ仕事の符号を変えたもの
_Ee=sp.simplify(En.subs(beta,eps*h**2/(4*sp.pi**2*m)))       # 運動方程式と量子条件から出した E_n
_g=lambda a,b: sp.simplify(_Ee.subs(n,a)-_Ee.subs(n,b))      # 光子のエネルギー
_lin=lambda f: f.subs(eps,0)+eps*sp.diff(f,eps).subs(eps,0)  # ε の1次まで
_g21,_g32=sp.simplify(_g(2,1)/_g(2,1).subs(eps,0)),sp.simplify(_g(3,2)/_g(3,2).subs(eps,0)); _rho=sp.simplify(_g(2,1)/_g(3,2))
_bc=sp.solve(sp.Eq(rn.subs(n,1),0),beta)[0]                  # n=1 の半径が 0 になる β
check(__file__, [('1','r_n',rn), ('2','位置エネルギー',_U), ('2','E_n',En), ('3','β_c',_bc),
                 ('4','n=2から1の倍率',_lin(_g21)), ('4','n=3から2の倍率',_lin(_g32)), ('4','ρ',_lin(_rho))], vals=_vals)
for _ep in (1e-3,1e-4):                  # 近似しない値とのずれは ε^2 の程度
    for _f in (_g21,_g32,_rho): assert abs(float((_f/_lin(_f)).subs(eps,_ep))-1)<3*_ep**2
_vq=n*h/(2*sp.pi*m*r); _need=m*_vq**2/r                      # 量子条件のもとで必要な向心力
_rat=(beta/r**3)/_need.subs(n,1)
_dev=sp.diff(_rho,eps).subs(eps,0)/_rho.subs(eps,0)*_rat.subs(beta,Gs*Rs*Ms*m)      # ρ の相対的なずれ（1次）
_Rth=sp.solve(sp.Eq(_dev,eta),Rs)[0]
_tex=[('2 E=-ke^2/2r',En,-k*e**2/(2*rn)), ('3 向心力',_need,n**2*h**2/(4*sp.pi**2*m*r**3)), ('5(i) 向心力',_need.subs(n,1),h**2/(4*sp.pi**2*m*r**3)), ('5(i) ε',_rat,4*sp.pi**2*m*beta/h**2),
      ('5(ii) ε',_rat.subs(beta,Gs*Rs*Ms*m),Gs*Ms*m/(k*e**2)*Rs/_a), ('5(ii) 万有引力/クーロン力',(Gs*Ms*m/r**2)/(k*e**2/r**2),Gs*Ms*m/(k*e**2)),
      ('5(ii) 仮想/万有引力',((Gs*Rs)*Ms*m/r**3/(Gs*Ms*m/r**2)).subs(r,_a),Rs/_a), ('5(iii) R',_Rth,sp.Rational(9,8)*eta*k*e**2/(Gs*Ms*m)*_a)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals:
        _s={**_s,Gs:.31,Ms:7.3,Rs:.57,eta:.023}; _x,_y=float(_c.subs(_s)),float(_f.subs(_s)); assert abs(_x-_y)<=1e-9*abs(_y), (_n,_x,_y)
assert not _rat.has(r) and not _rho.has(m,k,e,h)             # ε は r によらず、ρ から定数が消える
_net=(_need.subs(n,1)-beta/r**3-k*e**2/r**2)                 # n=1 のつり合いの式を r で走査
for _q in (.5,.99,1,1.01,3):
    _v={m:1.3,k:.8,e:.7,h:2.9}; _v[beta]=_q*float(_bc.subs(_v)); _w=[float(_net.subs(_v).subs(r,10**(j/20))) for j in range(-160,81)]
    assert any(p*q<0 for p,q in zip(_w,_w[1:]))==(_q<1) and (_q<1 or max(_w)<0), _q      # β≥β_c では引力がつねに過剰
