# J126-1 検証：動かされる導体パイプ中を落下する磁石（相対速度で決まる電磁ブレーキとエネルギー収支）
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,M,g,k,u,a,t=sp.symbols('m M g k u a t',positive=True)
v1=m*g/k
print('(1) v1=',v1,' P1=',sp.simplify(k*v1**2))
# (2) パイプ上向き速さ u：相対速さ w は m*0 = mg - k w -> w=v1。磁石の対地速度（下向き） = w-u
w=v1; Vdown=w-u
F=M*g+k*w           # パイプのつり合い：F - Mg - k w = 0
print('(2) Vdown=',Vdown,' F=',sp.simplify(F),' Phand=',sp.simplify(F*u),' Joule=',sp.simplify(k*w**2))
# エネルギー収支：手の仕事率 = パイプ位置E増加率 Mg u + 磁石位置E変化率 -mg Vdown + ジュール熱
print('  energy balance:',sp.simplify(F*u-(M*g*u-m*g*Vdown+k*w**2)))
# (3) u=v1 で静止。手の仕事率 - パイプ位置E増加率 = ジュール熱
print('(3) ',sp.simplify((F*u-M*g*u-k*w**2).subs(u,v1)))
# (4) 加速度 a で上昇：相対速度 wr（磁石がパイプに対して下向き）
wr=sp.Function('wr')
sol=sp.dsolve(sp.Eq(m*wr(t).diff(t),m*(g+a)-k*wr(t)),wr(t),ics={wr(0):m*g/k}).rhs
print('(4) w(t)=',sp.simplify(sol))
# 確認：対地座標で直接 磁石 m y'' = -mg + k(vp - y')（上向き正, vp=a t）
Fh=M*(g+a)+k*sol
print('    F(t)=',sp.simplify(Fh),' F(0)=',sp.simplify(Fh.subs(t,0)),' F(inf)=',sp.limit(Fh,t,sp.oo))
V=a*t-sol
print('    V(t)=',sp.expand(V))
# 数値積分（対地系）で照合
mn,gn,kn,an=0.2,9.8,4.0,3.0
def f(tt,y):  # y=[z_magnet, v_magnet] 上向き正
    vp=an*tt
    return [y[1], -gn + kn/mn*(vp-y[1])]
s=solve_ivp(f,[0,5],[0,-mn*gn/kn],rtol=1e-10,atol=1e-12,dense_output=True)
for tt in [0.5,1,3,5]:
    print(tt, s.sol(tt)[1], float(V.subs({a:an,g:gn,k:kn,m:mn,t:tt})))
# 長時間：V ≈ a(t - m/k) - mg/k
print('asym:',sp.simplify(sp.limit(V-(a*(t-m/k)-m*g/k),t,sp.oo)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_x=sp.Symbol('_x',positive=True)
_w1=sp.solve(sp.Eq(m*g,k*_x),_x)[0]                                         # 等速：重力と電磁力のつり合い（パイプが等速でも相対速さは同じ）
_Fc=sp.solve(sp.Eq(_x,M*g+k*_w1),_x)[0]                                     # パイプのつり合い
_ws=sp.dsolve(sp.Eq(m*wr(t).diff(t),m*(g+a)-k*wr(t)),wr(t),ics={wr(0):_w1}).rhs      # パイプから見た磁石
_Ft=M*g+M*a+k*_ws                                                           # パイプの運動方程式 F−Mg−kw=Ma
_c0=sp.expand(sp.limit(sp.expand(-_ws),t,sp.oo))                            # 磁石の速度−at → −aΔ−c
_De=-sp.diff(_c0,a); _cc=-_c0.subs(a,0); assert sp.diff(_De,a)==0
_vals=[{m:.23,M:.71,g:9.8,k:3.7,u:.34,a:2.9,t:.083}, {m:.57,M:1.9,g:9.8,k:2.3,u:1.3,a:1.7,t:.41}]
check(__file__, [('1','v_1',_w1), ('1','P_1',k*_w1**2), ('2','F',_Fc), ('2','手の仕事率',_Fc*u), ('4','F(t)',_Ft), ('4','t=0直後のF',_Ft.subs(t,0)),
                 ('4','十分時間が経った後のF',sp.limit(sp.expand(_Ft),t,sp.oo)), ('4','Δ',_De)], vals=_vals)
# 記述の欄 (2)(3)(4)
_desc=[('磁石の速度',m*g/k-u,_w1-u), ('ジュール熱',m**2*g**2/k,_Fc*u-M*g*u+m*g*(_w1-u)), ('静止する u',m*g/k,sp.solve(sp.Eq(_w1-_x,0),_x)[0]),
       ('手の仕事率の残り',m**2*g**2/k,((_Fc-M*g)*u).subs(u,_w1)), ('w(t)',m*(g+a)/k-m*a/k*sp.exp(-k*t/m),_ws), ('c',m*g/k,_cc)]
for _nm,_ans,_got in _desc:
    for _s in _vals: assert _ok(sp.N(sp.sympify(_ans).subs(_s)),sp.N(sp.sympify(_got).subs(_s))), _nm
# 数値積分（地面から見た磁石）と比べる
for tt in (.05,.2,.5,1,3,5): assert _ok(s.sol(tt)[1],(a*t-_ws).subs({a:an,g:gn,k:kn,m:mn,t:tt}))
