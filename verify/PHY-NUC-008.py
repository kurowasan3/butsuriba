# N67-1: d + 3He -> 4He + p, proton at 90 deg determines Q and B(3He); mirror nuclei Coulomb
import sympy as sp, numpy as np
Kd,Kp,Ka,Q=sp.symbols('K_d K_p K_a Q')
# masses ~ mass numbers: d=2, p=1, a=4 ; momentum^2 = 2 m K
eqs=[sp.Eq(2*2*Kd+2*1*Kp,2*4*Ka), sp.Eq(Kd+Q,Kp+Ka)]
s=sp.solve(eqs,[Ka,Q],dict=True)[0]; print('Q =',sp.simplify(s[Q]))
Qv=float(s[Q].subs({Kd:2.00,Kp:15.49})); print('Q=',Qv)
Bd,Ba,Bt=2.22,28.30,8.48
BHe3=Ba-Bd-Qv; print('B(3He)=',BHe3,' diff',Bt-BHe3)
# vector check: build momenta
pd=np.array([np.sqrt(2*2*2.00),0]); pp=np.array([0,np.sqrt(2*1*15.49)]); pa=pd-pp
Kav=pa@pa/(2*4); print('K_alpha',Kav,' energy check Q', Kav+15.49-2.00)
print('alpha angle below axis (deg)',np.degrees(np.arctan2(-pa[1],pa[0])))

# ---- new (5): general-angle Q equation and single-valuedness condition ----
th=sp.symbols('theta'); m=1
Kd_,Kp_=sp.symbols('Kd Kp',positive=True)
Ka_gen=(2*Kd_+Kp_-2*sp.sqrt(2*Kd_*Kp_)*sp.cos(th))/4
# check against vector momentum
pdv=sp.Matrix([sp.sqrt(4*Kd_),0]); ppv=sp.sqrt(2*Kp_)*sp.Matrix([sp.cos(th),sp.sin(th)])
pav=pdv-ppv
print('Ka from vectors - formula =',sp.simplify(pav.dot(pav)/8-Ka_gen))
Qgen=sp.simplify(Kp_+Ka_gen-Kd_)
print('Q(theta) =',Qgen,'; at 90deg:',sp.simplify(Qgen.subs(th,sp.pi/2)))
# numeric example: given Q=18.36, Kd=2: each theta gives one Kp
x=sp.symbols('x')
for thv in [0,np.pi/3,np.pi/2,2.5,np.pi]:
    poly=5*x**2-2*np.sqrt(2*2.0)*np.cos(thv)*x-(2*2.0+4*Qv)
    roots=[complex(r) for r in sp.Poly(poly,x).nroots()]
    pos=[r.real**2 for r in roots if abs(r.imag)<1e-12 and r.real>0]
    print('  theta=%.2f positive Kp roots:'%thv,pos)
# CM condition equivalence: w>V  <=>  Q > -Kd/2
Qs=sp.symbols('Q_s')
w2=sp.Rational(4,5)*(sp.Rational(3,5)*Kd_+Qs); V2=sp.Rational(2,25)*Kd_
print('w^2-V^2 (in KE units) =',sp.factor(w2-V2),' -> zero at Q=',sp.solve(w2-V2,Qs))
# Check CM decomposition: lab total KE = CM KE + 1/2 (5m)V^2
print('CM KE before:',sp.simplify(Kd_-sp.Rational(5,2)*(sp.sqrt(4*Kd_)/5)**2))
# example with Q<-Kd/2 : forward two roots, backward none
Qbad=-2.2; Kdv=4.0   # 2Kd+4Q<0 but reaction allowed (3Kd/5+Q>0)
for thv in [0.2,np.pi-0.2]:
    poly=5*x**2-2*np.sqrt(2*Kdv)*np.cos(thv)*x-(2*Kdv+4*Qbad)
    roots=[complex(r) for r in sp.Poly(poly,x).nroots()]
    print('  Q=-2.2,Kd=4 theta=%.2f positive roots count:'%thv,len([r for r in roots if abs(r.imag)<1e-12 and r.real>0]))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_mp,_mn,_B=sp.symbols('m_p m_n B',positive=True); _P,_D=sp.symbols('K_p K_d',positive=True); _Q=sp.Symbol('Q_v')
_mass=lambda Z,N,b: Z*_mp+N*_mn-b                                 # 静止エネルギー＝核子の和－結合エネルギー
_Q1=sp.expand(_mass(1,1,sp.Rational('2.22'))+_mass(2,1,_B)-_mass(2,2,sp.Rational('28.30'))-_mass(1,0,0)); assert _Q1.free_symbols=={_B}
_pa=sp.Matrix([sp.sqrt(4*_D),0])-sp.sqrt(2*_P)*sp.Matrix([sp.cos(th),sp.sin(th)])      # α の運動量（質量は質量数）
_Kag=sp.expand(_pa.dot(_pa))/8; _Qg=_P+_Kag-_D; _r=sp.pi/2
_n0={_D:sp.Rational(2),_P:sp.Rational('15.49')}
_Qn=_Qg.subs(th,_r).subs(_n0); _Bn=sp.solve(sp.Eq(_Q1,_Qn),_B)[0]
_p90=_pa.subs(th,_r).subs(_n0); _tan=float(-_p90[1]/_p90[0]); _phi=np.degrees(np.arctan(_tan)); assert _p90[1]<0<_p90[0]    # 陽子と反対側
check(__file__, [('1','Q',_Q1), ('2','K_α',_Kag.subs(th,_r)), ('3','Q（式）',_Qg.subs(th,_r)), ('3','Q（値）',round(float(_Qn)+1e-9,2)),
                 ('3','B',round(float(_Bn),2)), ('4','tanφ',round(_tan,2)), ('4','φ',round(_phi)), ('5','Q',_Qg)],
      vals=[{_B:6.3,_D:1.7,_P:9.4,th:.8}, {_B:8.9,_D:3.1,_P:4.6,th:2.2}])
# (5)(ii) 重心系：全運動量 √(4K_d)、全質量 5
_V2=4*_D/25/2; _Ec=_D-4*_D/10+_Q; _w2=_Ec*sp.Rational(4,5)          # ½mV²、重心系の全運動エネルギー（反応後）、陽子の取り分
_tex=[('1 28.30-2.22',float(_Q1.subs(_B,0)),26.08), ('5 ½mw²',_w2,sp.Rational(4,5)*(sp.Rational(3,5)*_D+_Q)), ('5 ½mV²',_V2,sp.Rational(2,25)*_D),
      ('5 Q の境目',sp.solve(sp.Eq(_w2,_V2),_Q)[0],-_D/2)]             # 名前、計算、答え
for _n,_c,_a in _tex:
    for _s in ({_D:1.7,_Q:2.9},{_D:3.1,_Q:-.6}): assert abs(float(sp.sympify(_c-_a).subs(_s)))<1e-9, _n
def _cnt(kd,qv,t):                                                # 与えた θ に対する K_p の個数（エネルギー保存の式の正の解）
    A,B_,C_=1.25,-np.sqrt(2*kd)*np.cos(t)/2,-kd/2-qv; D_=B_*B_-4*A*C_
    return 0 if D_<0 else sum((-B_+g*np.sqrt(D_))/(2*A)>1e-9 for g in (1,-1))
for _kd in (2.,4.7):
    for _qv in np.linspace(-.599,1.5,43)*_kd:                      # 反応が起こりうる範囲 Q>-3K_d/5 を走査
        assert all(_cnt(_kd,_qv,t)==1 for t in np.linspace(0,np.pi,181))==(_qv>-_kd/2), (_kd,_qv)
print('PHY-NUC-008：答えの式',len(_tex),'個と一致','  Q,B,tanφ,φ =',float(_Qn),float(_Bn),_tan,_phi)
