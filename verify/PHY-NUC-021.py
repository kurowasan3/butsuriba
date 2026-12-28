# Q198-1 原子核に閉じ込められる粒子の条件（相対論的運動エネルギー pc と 1/R の相殺）
import sympy as sp
hc,ke2,R,Z,mc2=sp.symbols('hc ke2 R Z mc2',positive=True)
p_c=hc/(4*R)                         # λ=4R
V0=3*ke2*Z/(2*R)                     # 一様帯電球の中心の位置エネルギーの深さ
Zc=sp.solve(sp.Eq(p_c,V0),Z)[0]; print('Zc=',Zc)
num={hc:1240,ke2:1.44,R:7.0}
print('pc(R=7fm) MeV',sp.N(p_c.subs(num),3),' Zc',sp.N(Zc.subs(num),5))
# 非相対論的に扱った場合 (電子 0.511 MeV)
K_nr=(p_c**2/(2*mc2)); print('K_nr MeV',sp.N(K_nr.subs(num).subs(mc2,0.511),4))
Zc_nr=sp.solve(sp.Eq(K_nr,V0),Z)[0]; print('Zc_nr=',sp.simplify(Zc_nr),sp.N(Zc_nr.subs(num).subs(mc2,0.511),4))
# 正確な相対論的運動エネルギー（電子）
K=sp.sqrt(p_c**2+mc2**2)-mc2
print('electron exact K',sp.N(K.subs(num).subs(mc2,0.511),5),' Zc exact',sp.N(sp.solve(sp.Eq(K,V0),Z)[0].subs(num).subs(mc2,0.511),5))
# μ粒子 105.7 MeV
Km=K.subs(mc2,105.7); print('muon K',sp.N(Km.subs(num),4),' Zc',sp.N(sp.solve(sp.Eq(Km,V0),Z)[0].subs(num),4))
# 電子で R=3.5fm でも同じか
print('electron exact Zc R=3.5', sp.N(sp.solve(sp.Eq(K,V0),Z)[0].subs({hc:1240,ke2:1.44,R:3.5,mc2:0.511}),5))

# ---- new (4): general Z_c(R), monotonic, limits, crossover R* ----
Zc_gen=sp.Rational(2,3)/ke2*(sp.sqrt((hc/4)**2+(mc2*R)**2)-mc2*R)
print('Z_c(R) vs solve:',sp.simplify(Zc_gen-sp.solve(sp.Eq(K,V0),Z)[0]))
print('dZc/dR =',sp.simplify(sp.diff(Zc_gen,R)),' (negative)')
print('R->0 :',sp.limit(Zc_gen,R,0),'  leading R->oo:',sp.simplify(sp.limit(Zc_gen*R,R,sp.oo)),' vs nr:',sp.simplify(Zc_nr*R))
Rstar=sp.solve(sp.Eq(p_c,mc2),R)[0]; print('R* =',Rstar,' electron',float(Rstar.subs({hc:1240,mc2:0.511})),' muon',float(Rstar.subs({hc:1240,mc2:106})))
print('muon Zc(7fm) with mc2=106:',float(Zc_gen.subs({hc:1240,ke2:1.44,R:7.0,mc2:106})))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_sig=lambda q,d: float(f'{float(q):.{d-1}e}')                # 有効数字 d 桁に丸める
_h,_c,_m,_k,_e=sp.symbols('h c m k e',positive=True)
_pc=_h/(4*R)*_c                                              # 半波長が直径 2R に入る：λ=4R、p=h/λ
_dep=3*_k*Z*_e**2/(2*R); _r2=_m*_c**2
_Kx=sp.sqrt(_pc**2+_r2**2)-_r2; _Kn=(_h/(4*R))**2/(2*_m)
_zc=lambda K_: sp.solve(sp.Eq(K_,_dep),Z)[0]                 # K = 深さ となる Z
_Rs=sp.solve(sp.Eq(_pc,_r2),R)[0]
_el={_h:1240,_c:1,_k:1.44,_e:1,_m:.511}; _mu={**_el,_m:106}  # 問題文の値（c=e=1 とし、hc, ke^2, mc^2 の値を入れる）
_at=lambda f,s,Rv=7.0: float(f.subs(s).subs(R,Rv))
_ok=lambda K_,Zv,s,Rv: _at(K_,s,Rv)<_at(_dep.subs(Z,Zv),s,Rv)
_Zmin=[next(z for z in range(1,1000) if _ok(_pc,z,_el,Rv)) for Rv in (.7,7.0,70)]      # 整数 Z を順に試す
assert len(set(_Zmin))==1
check(__file__, [('1','pc',_sig(_at(_pc,_el),2)), ('2','最小の Z',_Zmin[1]), ('3','K',_sig(_at(_Kn,_el),2)), ('4','(i) Z_c',_zc(_Kx)), ('4','(iii) 長さの目安',_Rs)],
      vals=[{_h:2.3,_c:1.7,_m:.6,_k:.8,_e:1.3,R:.9}, {_h:5.1,_c:.7,_m:2.2,_k:1.9,_e:.4,R:.35}])
_a4,_b4=_h*_c/4,_r2*R
_tex=[('1 式',_pc,_h*_c/(4*R),0), ('1 倍率',_at(_pc,_el)/.511,87,2), ('2 式',_zc(_pc),_h*_c/(6*_k*_e**2),0), ('2 数値',_at(_zc(_pc),_el),143.5,4),
      ('3 Z',_at(_zc(_Kn),_el),6.2e3,2), ('3 過大評価',_at(_Kn/_pc,_el),43,2),
      ('4(i) 変形',_zc(_Kx)*3*_k*_e**2/2,_a4**2/(sp.sqrt(_a4**2+_b4**2)+_b4),0), ('4(ii) R→0',sp.limit(_zc(_Kx),R,0),_h*_c/(6*_k*_e**2),0),
      ('4(ii) R→∞',sp.limit(sp.simplify(_zc(_Kx)*R),R,sp.oo)/R,(_h*_c)**2/(48*R*_k*_e**2*_r2),0), ('4(iii) 電子',_at(_Rs,_el),600,1), ('4(iii) μ',_at(_Rs,_mu),2.9,2)]
for _n,_x,_f,_d in _tex:                 # 記述欄の式・数値（名前、計算、答え、有効数字の桁。0 は式）
    for _s in ({_h:2.3,_c:1.7,_m:.6,_k:.8,_e:1.3,R:.9},{_h:5.1,_c:.7,_m:2.2,_k:1.9,_e:.4,R:.35}):
        _p,_q=float(sp.sympify(_x).subs(_s)),float(sp.sympify(_f).subs(_s)); assert abs((_sig(_p,_d) if _d else _p)-_q)<=1e-9*abs(_q), (_n,_p,_q)
assert abs(_at(_Kx,_el)/_at(_pc,_el)-1)<.02                  # K≒pc（ずれ 1.2%）
assert not _zc(_pc).has(R) and _zc(_Kn).has(R)
for _s in (_el,_mu):                     # Z_c は R の減少関数
    _z=[_at(_zc(_Kx),_s,10**(j/10)) for j in range(-20,41)]; assert all(p>q for p,q in zip(_z,_z[1:]))
assert abs(_at(_zc(_Kx)/_zc(_pc),_el)-1)<.02                 # 電子は (2) の極限に近い
_dv={Rv:[_at(_zc(_Kx)/_zc(f),_mu,Rv)-1 for f in (_pc,_Kn)] for Rv in (2.0,_at(_Rs,_mu),4.0,5.0,7.0)}      # μ粒子の Z_c の、(2) の極限・(3) の極限からのずれ
assert all(abs(q)>.1 for q in _dv[_at(_Rs,_mu)])             # R=R* ではどちらの極限からも離れている（R=7 fm では (3) の極限と 4% しか違わない）
print('μ粒子 R: Z_c/極限-1 =',_dv)
# (iii) μ粒子：R=3 fm では (i) の式と両極限の式が離れ、R=7 fm では (3) の極限の式に近い
_z3=[_at(_zc(f),_mu,Rv) for Rv in (3.0,7.0) for f in (_Kx,_Kn)]+[_at(_zc(_Kx),_el)]
assert [round(q) for q in _z3]==[58,70,29,30,142] and all(p>q for p,q in zip(*(lambda d:(d,d[1:]))([abs(_dv[Rv][1]) for Rv in (2.0,4.0,5.0,7.0)]))), _z3
