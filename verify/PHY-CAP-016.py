# T20242-1 エレクトレット発電：等価電池と操作の違いによる発熱
import sympy as sp
Q,q,z,h,d,eps,e0,S=sp.symbols('Q q z h d epsilon epsilon0 S',positive=True)
# 電場（上向き正）：誘電体中 (Q-q)/(eps S)，すき間 -q/(e0 S)
phi_top_minus_bottom = -((Q-q)*d/(eps*S) - q*z/(e0*S))
qz=sp.solve(sp.Eq(phi_top_minus_bottom,0),q)[0]
print('q(z)=',sp.simplify(qz))
E0=Q*d/(eps*S); Cd=eps*S/d; Cg=e0*S/z
print('phi = q(1/Cd+1/Cg)-E0 ?',sp.simplify(phi_top_minus_bottom-(q*(1/Cd+1/Cg)-E0)))
# エネルギー（電場のエネルギー）
U=lambda qq,zz: (Q-qq)**2*d/(2*eps*S)+qq**2*zz/(2*e0*S)
F=lambda qq: qq**2/(2*e0*S)   # 上電極に働く引力
# 電荷一定での引力 = -dU/dz
print('F=-dU/dz:',sp.simplify(-sp.diff(U(q,z),z)+F(q)))
qh=qz.subs(z,h)
# 操作P：z=0で閉(q=Q)→開いてhへ→閉→開いて0へ→閉
W_P=F(Q)*h - F(qh)*h
H1=U(Q,h)-U(qh,h) + 0   # 閉じたとき：電池仕事なし（外部回路は抵抗だけ）、q変化分のエネルギーが熱
H2=U(qh,0)-U(Q,0)
print('P: heat=work?',sp.simplify(H1+H2-W_P))
HP=sp.factor(sp.simplify(W_P))
Ch=1/(1/Cd+1/Cg.subs(z,h))
print('P heat formula check',sp.simplify(HP-(Q-qh)**2/2*(1/Ch+1/Cd)))
print('HP=',HP)
# 操作R：閉じたままゆっくりhへ→開いて0へ→閉
W_up=sp.integrate(F(qz),(z,0,h))
W_R=W_up - F(qh)*h
H_R=U(qh,0)-U(Q,0)
print('R: work=heat?',sp.simplify(W_R-H_R),'  H_R=(Q-qh)^2/(2Cd)?',sp.simplify(H_R-(Q-qh)**2/(2*Cd)))
# ゆっくり上げる間の熱が0であること：準静的ならエネルギー収支 W_up = U(qh,h)-U(Q,0)
print('quasi-static up: W_up = dU ?',sp.simplify(W_up-(U(qh,h)-U(Q,0))))
print('ratio HP/HR =',sp.simplify(HP/H_R))
# 数値例
import random
vals={Q:1.3,d:0.7,eps:2.1,e0:0.9,S:1.7,h:0.8}
print({k:float(v.subs(vals)) for k,v in [('HP',HP),('HR',H_R),('WP',W_P)]})

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_up=lambda below,above: (below-above)/(2*S)                 # 面に平行な平面電荷の重ね合わせによる電束密度（上向き正）
_phi=-(_up(Q-q,-Q+q)/eps*d+_up(Q-q-Q,q)/e0*z)               # 下電極から上電極まで −E を足す
_E0=-_phi.subs(q,0); _i1=sp.diff(_phi,q).subs(z,0); _i2=sp.simplify(sp.diff(_phi,q)-_i1)
_qz=sp.solve(_phi,q)[0]
_F=q*_up(Q-q-Q,0)/e0                                        # 上電極が受ける力：ほかの電荷がつくる電場×q（上向き正）
_x=sp.symbols('_x')
_heat=lambda a,b,zz: sp.simplify(-sp.integrate(_phi.subs({q:_x,z:zz}),(_x,a,b)))   # R dq/dt=−φ なので ∫φ²/R dt=−∫φdq
_qa,_qb=_qz.subs(z,0),_qz.subs(z,h)                         # 操作を1つずつ：z=0 で閉 → 開いて h → 閉 → 開いて 0 → 閉
_h1,_h2=_heat(_qa,_qb,h),_heat(_qb,_qa,0)
_vals=[{Q:1.3,q:.47,z:.52,h:.83,d:.71,eps:2.1,e0:.9,S:1.7}, {Q:.6,q:-1.1,z:1.9,h:2.7,d:.34,eps:1.55,e0:.37,S:.8}]
check(__file__, [('1','φ',_phi), ('1','E_0',_E0), ('1','C_1',1/_i1), ('1','C_2(z)',1/_i2), ('2','q(z)',_qz), ('3','力の大きさ',-_F),
                 ('4','H_P',_h1+_h2), ('5','H_R',_h2), ('5','H_P/H_R',(_h1+_h2)/_h2)], vals=_vals)
for _v in _vals: assert float(_F.subs(_v))<0                 # (3) q の符号によらず下向き
# 数値積分：R dq/dt=−φ(q,z)。発熱と外力の仕事を別々に積分して比べる
import numpy as np
from scipy.integrate import solve_ivp
for _v in _vals:
    _n={s.name:float(c) for s,c in _v.items()}; _Q,_h,_d,_e,_e0,_S=(_n[s] for s in ('Q','h','d','epsilon','epsilon0','S')); _R=1.3
    _p=lambda y,zz: -(_Q-y)*_d/(_e*_S)+y*zz/(_e0*_S)
    _T=_R/(_d/(_e*_S))                                       # 最も長い時定数（z=0）
    def _run(y0,zf,uf,T):                                    # zf：位置，uf：速さ。返り値は 電荷・発熱・外力の仕事
        r=solve_ivp(lambda tt,y:[-_p(y[0],zf(tt))/_R,_p(y[0],zf(tt))**2/_R,y[0]**2/(2*_e0*_S)*uf(tt)],[0,T],[y0,0,0],rtol=1e-10,atol=1e-13); assert r.success; return r.y[:,-1]
    _f=lambda y: y*y/(2*_e0*_S)
    _HP,_HR=[float(s.subs(_v)) for s in (_h1+_h2,_h2)]
    _a=_run(_Q,lambda s:_h,lambda s:0,25*_T); _b=_run(_a[0],lambda s:0,lambda s:0,25*_T)
    assert _ok(_a[1]+_b[1],_HP,1e-6) and _ok(_f(_Q)*_h-_f(_a[0])*_h,_HP,1e-6) and _ok(_b[0],_Q,1e-6)      # P：発熱＝外力の仕事，もとに戻る
    _res=[]
    for _m in (400,800):                                     # R：動かす時間を2倍にすると，途中の発熱は半分
        _c=_run(_Q,lambda s:_h*s/(_m*_T),lambda s:_h/(_m*_T),_m*_T); _c2=_run(_c[0],lambda s:_h,lambda s:0,25*_T); _g=_run(_c2[0],lambda s:0,lambda s:0,25*_T)
        _res.append(_c[1]+_c2[1]); assert _ok(_c[2]-_f(_c2[0])*_h,_c[1]+_c2[1]+_g[1],1e-6) and _ok(_g[1],_HR,1e-6)
    assert _res[1]<.03*_HR and abs(_res[0]/_res[1]-2)<.1
