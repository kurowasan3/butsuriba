# J061-1: boiling under a free piston: latent heat = Delta U + p Delta V
import sympy as sp
P,R,T0,M,L,p0,S,mw=sp.symbols('P R T_0 M L p_0 S m_w',positive=True)
# boiling: mass rate P/L ; volume rate (P/L)/M * R T0/p0
u1=P/L/M*R*T0/(p0*S); dh=mw/M*R*T0/(p0*S)
frac=sp.simplify(p0*S*u1/P)
# after: n=mw/M, Cp=4R (Cv=3R): dT/dt=P/(n*4R); dV/dt=nR dT/dt/p0
n=mw/M; dTdt=P/(n*4*R); u2=sp.simplify(n*R*dTdt/(p0*S))
print('u1=',u1,' dh=',dh,' frac=',frac,' u2=',u2,' u1/u2=',sp.simplify(u1/u2))
Lsol=sp.solve(sp.Eq(u1/u2, sp.Symbol('u1')/sp.Symbol('u2')),L); print('L=',Lsol)
vals={R:8.31,T0:373,M:1.8e-2,L:2.26e6}
print('frac=',float(frac.subs(vals)),' u1/u2=',float((u1/u2).subs(vals)))
# alternative: first law per mole: Q = L*M per mol; W = p0*v_gas = R T0; dU = L M - R T0
print('dU per kg =',float((L-R*T0/M).subs(vals)))
# independent check of u2 via first law: Q = dU + W ; dU = n*3R dT ; W = n R dT ; => dT = Q/(4nR); W/Q = 1/4
print('W/Q after =',sp.Rational(1,4), ' -> u2 = P/(4 p0 S) consistent:', sp.simplify(u2-P/(4*p0*S))==0)
vals2={R:8.3,T0:373,M:1.8e-2,L:2.3e6}
print('problem values: f=',float(frac.subs(vals2)),' u1/u2=',float((u1/u2).subs(vals2)))

# 登録した答えとの照合
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_v=[{P:310.,R:8.31,T0:371.,M:.021,L:1.9e6,p0:1.02e5,S:.013,mw:.0037},{P:47.,R:8.31,T0:329.,M:.046,L:.81e6,p0:.93e5,S:.0061,mw:.0112}]
_dT,_dV=sp.symbols('dT dV')                                     # 全部気化した後：熱力学第一法則と状態方程式（1 s あたり）
_s2=sp.solve([sp.Eq(P,n*3*R*_dT+p0*_dV),sp.Eq(p0*_dV,n*R*_dT)],[_dT,_dV]); _u2=_s2[_dV]/S
_t=mw*L/P; _u1=n*R*T0/p0/S/_t                                   # 沸騰：全部気化するまでの時間と、その間に増えた体積
_a,_b=sp.symbols("u1' u2'",positive=True)
_Ls=sp.solve(sp.Eq(_u1/_u2,_a/_b),L)[0]                          # 速さの比から蒸発熱（電力は消える）
_v5=[{**_v[0],_a:.031,_b:.093},{**_v[1],_a:.0127,_b:.0291}]
_r2=lambda x: float(f'{float(x):.1e}')                          # 有効数字2桁に丸める
_tex=[('1 Δh',n*R*T0/p0/S,mw*R*T0/(M*p0*S),_v), ('2 u1',_u1,P*R*T0/(M*L*p0*S),_v), ('3 f',p0*S*_u1/P,R*T0/(M*L),_v),
      ('3 f の値',_r2((p0*S*_u1/P).subs(vals2)),7.5e-2,[{}]), ('4 u2',_u2,P/(4*p0*S),_v), ('4 u1/u2',_u1/_u2,4*R*T0/(M*L),_v),
      ('4 u1/u2 の値',_r2((_u1/_u2).subs(vals2)),.30,[{}]), ("5 L'",_Ls,4*R*T0*_b/(M*_a),_v5)]
for _n,_c,_f,_vs in _tex:                # 名前、計算、答え、値の組
    for _s in _vs: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
assert P not in _Ls.free_symbols
print('PHY-THD-030：答えの式',len(_tex),'個と一致')
