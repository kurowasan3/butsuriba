# Two isolated parallel plates with charges Q1 (lower), Q2 (upper); partial dielectric slab thickness t on lower plate
import sympy as sp
Q1,Q2,e0,er,L,M,d,t,b,m=sp.symbols('Q1 Q2 epsilon0 epsilon_r L M d t b m',positive=True)
S=L*M
# (1) sheet superposition: unknown surface charges a(outer low), c(inner low), e(inner up), f(outer up)
a,c,e,f=sp.symbols('a c e f')
# field inside lower conductor (z<0..0) and upper conductor =0 : field = sum sign*sigma/(2e0)
eqs=[sp.Eq(a+c,Q1),sp.Eq(e+f,Q2),
     sp.Eq((-a + c + e + f),0),   # inside lower conductor: sheets above push down: field(+z) = (a - c - e - f)/(2 e0 S)=0
     sp.Eq((a + c + e - f),0)]    # inside upper conductor
print('(1)',sp.solve(eqs,[a,c,e,f]))
Q=(Q1-Q2)/2
dp=d-t+t/er
sa,sb=sp.symbols('sa sb')
sol=sp.solve([sp.Eq(sa*dp,sb*d),sp.Eq(sa*M*b+sb*M*(L-b),Q)],[sa,sb])
print('(2) sa=',sp.simplify(sol[sa]),' sb=',sp.simplify(sol[sb]))
C=e0*M*(b/dp+(L-b)/d)
V=sp.simplify(Q/C); print('(3) V=',V, ' check V=sa*dp/e0:',sp.simplify(V-sol[sa]*dp/e0))
print('    bound charge top surface density:',sp.simplify(sol[sa]*(1-1/er)))
U=Q**2/(2*C)
F=sp.simplify(-sp.diff(U,b)); print('(4) F=',sp.factor(F))
Fexp=Q**2*e0*M*(1/dp-1/d)/(2*C**2); print('    matches formula:',sp.simplify(F-Fexp)==0)
# (5) speed when fully inserted from b=0 (frictionless), slab mass m
v=sp.sqrt(2*(U.subs(b,0)-U.subs(b,L))/m); print('(5) v^2=',sp.factor(sp.simplify(v**2)))
# numeric sanity: Q1=Q2 -> no force
print('Q1=Q2 force:',sp.simplify(F.subs(Q2,Q1)))
# independent check: force from field energy density integration (vacuum region energy + dielectric region energy)
Ea=sol[sa]/e0; Eb=sol[sb]/e0
Ufield=sp.Rational(1,2)*e0*Eb**2*M*(L-b)*d + M*b*(sp.Rational(1,2)*e0*Ea**2*(d-t)+sp.Rational(1,2)*e0*er*(Ea/er)**2*t)
print('field-energy route equal U:',sp.simplify(Ufield-U)==0)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
# 面の電荷の重ね合わせで解く。上向き正。a：誘電体のある部分，b：ない部分。1〜4：P1下面・P1上面・P2下面・P2上面，p：誘電体上面の分極電荷（下面は −p）
_a1,_a2,_a3,_a4,_b1,_b2,_b3,_b4,_p,_dl=sp.symbols('a1 a2 a3 a4 b1 b2 b3 b4 p _dl')
_E=lambda lo,up: (sum(lo)-sum(up))/(2*e0)
_Ed,_Ea,_Eb=_E([_a1,_a2,-_p],[_p,_a3,_a4]),_E([_a1,_a2,-_p,_p],[_a3,_a4]),_E([_b1,_b2],[_b3,_b4])   # 誘電体中，その上のすき間，ない部分
_eq=[_E([_a1],[_a2,-_p,_p,_a3,_a4]),_E([_a1,_a2,-_p,_p,_a3],[_a4]),_E([_b1],[_b2,_b3,_b4]),_E([_b1,_b2,_b3],[_b4]),   # 導体の中の電場 0
     _p-(er-1)*e0*_Ed,_Ed*t+_Ea*(d-t)-_Eb*d,                                                       # 分極 P=(εr−1)ε0E，等電位
     M*(b*(_a1+_a2)+(L-b)*(_b1+_b2))-Q1,M*(b*(_a3+_a4)+(L-b)*(_b3+_b4))-Q2]                        # 電気量の保存
_un=[_a1,_a2,_a3,_a4,_b1,_b2,_b3,_b4,_p]
_z=sp.solve(_eq+[_a1-_b1-_dl],_un,dict=True)[0]              # 外側の電荷の片寄り _dl を仮においても，面ごとの合計は変わらない
_tot=lambda u,w: sp.simplify(M*(b*_z[u]+(L-b)*_z[w]))
_f=[_tot(_a1,_b1),_tot(_a2,_b2),_tot(_a3,_b3),_tot(_a4,_b4)]; assert not any(s.has(_dl) or s.has(b) or s.has(er) for s in _f)
_z={u:sp.simplify(w.subs(_dl,0)) for u,w in _z.items()}
_vals=[{Q1:2.3,Q2:.9,e0:.7,er:2.6,L:1.7,M:.8,d:.55,t:.31,b:.62,m:.43}, {Q1:.95,Q2:.41,e0:1.6,er:4.7,L:.9,M:2.2,d:1.3,t:.45,b:.71,m:1.8}]
check(__file__, [('1','P_1の下面',_f[0]), ('1','P_1の上面',_f[1]), ('1','P_2の下面',_f[2]), ('1','P_2の上面',_f[3])], vals=_vals)
_Vv=(_Eb*d).subs(_z)                                        # 極板間の電位差（P1 が高い）
_u=sp.simplify(((e0*_Eb**2*(L-b)*d+(e0*_Ea**2*(d-t)+er*e0*_Ed**2*t)*b)*M/2).subs(_z))             # 極板間の電場のエネルギー
_Ff=-sp.diff(_u,b); _v2=2*(_u.subs(b,0)-_u.subs(b,L))/m
_d1=d-(1-1/er)*t; _K=b*d+(L-b)*_d1
_tex=[('1 V0',_Vv.subs(b,0),(Q1-Q2)*d/(2*e0*L*M)), ('2 σa',_z[_a2],(Q1-Q2)*d/(2*M*_K)), ('2 σb',_z[_b2],(Q1-Q2)*_d1/(2*M*_K)),
      ('2 分極電荷',_z[_p],(er-1)*(Q1-Q2)*d/(2*er*M*_K)),     # 上面。計算でも正（電場と分極は P1→P2 の向き）
      ('3 V',_Vv,(Q1-Q2)*d*_d1/(2*e0*M*_K)), ('4 F',_Ff,(Q1-Q2)**2*(d-_d1)*d*_d1/(8*e0*M*_K**2)),
      ('5 v',sp.sqrt(_v2),sp.Abs(Q1-Q2)/2*sp.sqrt((er-1)*t/(er*e0*L*M*m)))]
for _n,_c,_g in _tex:                    # 記述欄の式（名前、計算、答え）
    for _v in _vals: assert _ok(sp.sympify(_g).subs(_v),sp.sympify(_c).subs(_v)), _n
import numpy as np
from scipy.integrate import solve_ivp
for _v in _vals:
    assert float(_z[_p].subs(_v))>0 and float(_Ed.subs(_z).subs(_v))>0       # 電場は P1→P2 の向き。上面の分極電荷は正，P1 に接する下面は負
    assert float(_z[_a2].subs(_v))>float(_z[_b2].subs(_v))
    _fb=sp.lambdify(b,_Ff.subs({s:c for s,c in _v.items() if s is not b}),'numpy'); _l,_mm=_v[L],_v[m]
    _g=_fb(np.linspace(0,_l,201)); assert (_g>0).all() and (np.diff(_g)<0).all()                 # いつも引き込む向きで，入るほど弱まる
    _hit=lambda s,y:y[0]-_l
    _hit.terminal=True
    _r=solve_ivp(lambda s,y:[y[1],_fb(y[0])/_mm],[0,1e3],[1e-9,0],events=_hit,rtol=1e-10,atol=1e-13)   # 運動方程式の数値積分
    assert _r.t_events[0].size==1 and _ok(_r.y[1,-1],sp.sqrt(_v2).subs(_v),1e-6)
    assert all(abs(float(s.subs(Q2,Q1).subs(_v)))<1e-12 for s in (_z[_a2],_z[_b2],_z[_p],_Vv,_Ff,_v2))  # Q1=Q2 なら動かない
