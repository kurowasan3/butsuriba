# J141-1 検証: 質量分析計の準安定イオン（自由飛行区間での分裂）
import sympy as sp
e,V,R,M,M1,M2,f,B=sp.symbols('e V R M M1 M2 f B',positive=True)
# (1) 半径Rの条件
v=sp.sqrt(2*e*V/M); Bsol=sp.solve(sp.Eq(M*v/(e*B),R),B)[0]
mstar=lambda p: sp.simplify(p**2/(2*e*V))   # 見かけの質量 = eB^2R^2/(2V) = p^2/(2eV)
print('(1) B=',sp.simplify(Bsol),' m*=',sp.simplify(e*Bsol**2*R**2/(2*V)))
# (2) 自由飛行区間で分裂
v1=sp.sqrt(2*e*V/M1); p2=M2*v1; K2=sp.Rational(1,2)*M2*v1**2
print('(2) K2=',sp.simplify(K2),' B=',sp.simplify(p2/(e*R)),' m*=',mstar(p2))
# (3) 加速の割合fで分裂
Kf=f*e*V*M2/M1 + (1-f)*e*V
p3=sp.sqrt(2*M2*Kf); m3=sp.expand(mstar(p3)); print('(3) m*=',sp.factor(m3), ' f=0:',m3.subs(f,0),' f=1:',sp.simplify(m3.subs(f,1)))
# (4)
peaks=[58,43,29,15]
for a in peaks:
    for b in peaks:
        if b<a: print(a,'->',b, round(b*b/a,2))
# (5) B固定（M2の通常イオンを検出する条件）でV'を上げる
Vp=sp.symbols('Vp',positive=True)
sol=sp.solve(sp.Eq(M2**2*2*e*Vp/M1, 2*M2*e*V),Vp); print('(5) V\'=',sol)
# 数値確認: 運動を段階的に追う（M1=58,M2=43,V=1,e=1）
import numpy as np
M1n,M2n=58.0,43.0
vpar=np.sqrt(2*1/M1n); pfrag=M2n*vpar; print('numeric m*=',pfrag**2/2, 43**2/58)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
_vals=[{e:1.3,V:2.7,R:.83,M:1.9,M1:3.1,M2:1.4,f:.37},{e:.6,V:.9,R:1.7,M:.7,M1:5.3,M2:4.1,f:.81}]
def _hit(ms,vel,en,Rn):                             # 半径 Rn の四分円を回って検出器に入る B を、運動方程式の数値積分で求める
    def miss(Bn):                                   # 図の座標（右 x、上 y、手前 z）、B は +z。原点から +x 向きに入り、真下向きになった所の x
        ev=lambda t,Y:Y[2]; ev.terminal=True; ev.direction=-1
        o=solve_ivp(lambda t,Y:[Y[2],Y[3],*(en*np.cross([Y[2],Y[3],0],[0,0,Bn])[:2]/ms)],[0,1e3],[0,0,vel,0],events=ev,rtol=1e-10,atol=1e-13)
        x,y=o.y_events[0][0][:2]; assert y<0 and abs(x+y)<1e-7*abs(x); return x-Rn      # 下向きに曲がる
    b0=ms*vel/(en*Rn); return brentq(miss,.6*b0,1.7*b0,xtol=1e-13)
def _run(M1_,M2_,ff,Vn,en):                         # 一様な電場で V のうち ff まで親、残りを破片として加速。分裂で速度は変わらない
    ev=lambda t,Y:Y[0]-1; ev.terminal=True; Y=[0,0]
    for ms,xe in ((M1_,ff),(M2_,1.)):
        if xe<=Y[0]+1e-12: continue
        ev=lambda t,Y,xe=xe:Y[0]-xe; ev.terminal=True
        o=solve_ivp(lambda t,Y:[Y[1],en*Vn/ms],[0,1e3],Y,events=ev,rtol=1e-11,atol=1e-13); Y=o.y_events[0][0]
    return Y[1]
_ms=lambda Bn,s: s[e]*Bn**2*s[R]**2/(2*s[V])        # 問題文の見かけの質量
_B1,_K,_m2,_m3,_r5,_tex=[],[],[],[],[],[]
for _s in _vals:
    _en,_Vn,_Rn=_s[e],_s[V],_s[R]
    _b=_hit(_s[M],_run(_s[M],_s[M],1.,_Vn,_en),_en,_Rn); _B1.append(_b); _tex.append(('(1) m*=M',_ms(_b,_s),_s[M]))
    _vp=_run(_s[M1],_s[M2],1.,_Vn,_en); _K.append(_s[M2]*_vp**2/2); _m2.append(_ms(_hit(_s[M2],_vp,_en,_Rn),_s))
    _mf=lambda ff: _ms(_hit(_s[M2],_run(_s[M1],_s[M2],ff,_Vn,_en),_en,_Rn),_s)
    _m3.append(_mf(_s[f])); _scan=np.array([_mf(c) for c in np.linspace(0,1,9)]); assert (np.diff(_scan)<0).all()       # f とともに連続に減る
    _tex+=[('(3) 範囲の下端',_scan.min(),_s[M2]**2/_s[M1]), ('(3) 範囲の上端',_scan.max(),_s[M2])]
    _bf=_hit(_s[M2],_run(_s[M2],_s[M2],1.,_Vn,_en),_en,_Rn)                                                             # M2 のふつうのイオンの B に固定
    _r5.append(brentq(lambda c:_s[M2]*_run(_s[M1],_s[M2],1.,c*_Vn,_en)-_en*_bf*_Rn,1,10,xtol=1e-12))
_all=[(a,c) for a in peaks for c in peaks if c<a and abs(c*c/a-31.9)<=.05]; assert _all==[(58,43)] and round(43**2/58,1)==31.9       # 31.9 に丸まる組は1つだけ
assert sorted(round(c*c/a,1) for a in peaks for c in peaks if c<a)==[3.9,5.2,7.8,14.5,19.6,31.9]
_at=lambda L_: (lambda s: L_[_vals.index(s)])
check(__file__, [('1','B',_at(_B1)), ('2','運動エネルギー',_at(_K)), ('2','m^*',_at(_m2)), ('3','m^*',_at(_m3)),
                 ('4','親イオンの質量',_all[0][0]), ('4','破片イオンの質量',_all[0][1]), ('5','倍率',_at(_r5))], vals=_vals)
_tex.append(('(4) 見かけの質量',round(43**2/58,1),31.9))
for _n,_c,_a in _tex: assert abs(_c-_a)<=1e-6*abs(_a), _n
print('PHY-MAG-018：記述欄の式 4 個と一致')
