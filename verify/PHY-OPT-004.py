# N03-1: film over one slit, apparatus in air and in liquid
import sympy as sp, numpy as np
nf,dl,d,l,nl,X1,X2,x=sp.symbols('n_f delta d l n_l X1 X2 x',positive=True)
# optical path difference (A path - B path) at screen coordinate x (upward toward B), whole space index nl, film on B
opd = nl*d*x/l - (nf-nl)*dl
x0=sp.solve(sp.Eq(opd,0),x)[0]; print("x0 =",sp.simplify(x0))
sol=sp.solve([sp.Eq(X1,(nf-1)*dl*l/d), sp.Eq(-X2,(nf-nl)*dl*l/(nl*d))],[nf,dl],dict=True)[0]
print({k:sp.simplify(v) for k,v in sol.items()})
vals={X1:sp.Rational(10,1000),X2:sp.Rational(125,100000),nl:sp.Rational(16,10),d:sp.Rational(5,10000),l:1}
print("n_f =",sol[nf].subs(vals)," delta =",sol[dl].subs(vals))
lam=600e-9
print("spacing air(mm)",lam*1/0.5e-3*1e3,"liquid(mm)",lam/(1.6*0.5e-3)*1e3)
print("shift in fringes in liquid:", (1.5-1.6)*1e-5/lam)
# brute-force: exact geometry intensity maximum location (zero order) in liquid
dd,L=0.5e-3,1.0
xs=np.linspace(-5e-3,5e-3,2000001)
A=np.sqrt(L**2+(xs+dd/2)**2); B=np.sqrt(L**2+(xs-dd/2)**2)
opd_n=1.6*(A-B)-(1.5-1.6)*1e-5
print("zero-OPD x (mm):", xs[np.argmin(abs(opd_n))]*1e3)
opd_a=(A-B)-(0.5)*1e-5
xs2=np.linspace(0,20e-3,2000001);A=np.sqrt(L**2+(xs2+dd/2)**2); B=np.sqrt(L**2+(xs2-dd/2)**2)
print("air zero-OPD x (mm):", xs2[np.argmin(abs((A-B)-0.5e-5))]*1e3)

# 登録した答えとの照合
_lm=sp.symbols('lambda',positive=True); _mm=sp.symbols('m')
_xm=sp.solve(sp.Eq(opd,_mm*_lm),x)[0]                          # m 次の明線（光路差は真空中の波長で数える）
_x0a=_xm.subs({_mm:0,nl:1}); _x0l=_xm.subs(_mm,0); _sp=sp.simplify(_xm.subs(_mm,1)-_x0l)
_nf,_dl=[sol[z].subs(vals) for z in (nf,dl)]
_v3={nf:_nf,dl:_dl,d:sp.Rational(1,2000),l:1,_lm:sp.Rational(6,10**7)}
_rat=(_x0l/_sp).subs(_v3).subs(nl,sp.Rational(8,5))
_nz=sp.solve(sp.Eq(_x0l.subs(_v3),0),nl); assert len(_nz)==1
_vs=[{nf:1.47,dl:1.3e-5,d:.37e-3,l:1.21,nl:1.71,_lm:5.3e-7},{nf:1.62,dl:.7e-5,d:.61e-3,l:.83,nl:1.36,_lm:6.7e-7}]
_tab=[('1 x0',_x0a,(nf-1)*dl*l/d,_vs), ('2 間隔',_sp,_lm*l/(nl*d),_vs), ("2 x0'",_x0l,(nf-nl)*dl*l/(nl*d),_vs),
      ('3 n_f',_nf,1.50,[{}]), ('3 delta',_dl,1.0e-5,[{}]), ('4 倍率',abs(_rat),sp.Rational(5,3),[{}]), ('4 n_l',_nz[0],1.50,[{}])]
for _n,_c,_w,_vv in _tab:                                      # 名前、計算、答え、値の組
    for _s in _vv:
        _p,_q=float(sp.sympify(_c).subs(_s)),float(sp.sympify(_w).subs(_s)); assert abs(_p-_q)<=1e-9*abs(_q), _n
assert f'{float(abs(_rat)):.1f}'=='1.7' and _rat<0             # 約1.7倍、下向き
assert all(_x0a.subs(_s)>0 for _s in _vs)                      # 空気中は上向き
# 厳密な光路差が 0 の位置（近似のずれは (x/l)^2/2 の程度）
assert abs(xs2[np.argmin(abs((A-B)-0.5e-5))]/10e-3-1)<1e-4 and abs(xs[np.argmin(abs(opd_n))]/-1.25e-3-1)<1e-4
# 白色光：波長を変えても動かない明線は 0 次だけ
assert sp.diff(_xm,_lm).subs(_mm,0)==0 and sp.solve(sp.diff(_xm,_lm),_mm)==[0]
print('PHY-OPT-004：答えの式',len(_tab),'個と一致')
