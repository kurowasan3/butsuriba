# P39-1 液面の上昇に伴う見かけの大きさ（視角）の変化
import sympy as sp, numpy as np
from scipy.optimize import brentq
L,H,D,n=sp.symbols('L H D n',positive=True)
th_below=L/(H-D+D/n); th_above=n*L/H
print('continuity at D=H:',sp.simplify(th_below.subs(D,H)-th_above))
# 数値データからの逆算
inv0,inv1,invinf,D1=40.0,32.5,30.0,0.30
nn=inv0/invinf; LL=D1*(1-1/nn)/(inv0-inv1); HH=inv0*LL
print('n=',nn,' L=',LL,' H=',HH)
# 厳密な光線追跡で近軸近似を確認：端Aから出て眼に入る光線の角度
def exact_theta(Lv,Hv,Dv,nv):
    if Dv<Hv:
        f=lambda a: Dv*np.tan(a)+(Hv-Dv)*np.tan(np.arcsin(nv*np.sin(a)))-Lv
        a=brentq(f,0,np.arcsin(1/nv)-1e-9); return np.arcsin(nv*np.sin(a))
    else:
        return np.arctan(Lv/Hv)*1.0  # 眼の窓の直前まで液体，窓で屈折
for Dv in [0,0.1,0.3,0.39]:
    ex=exact_theta(LL,HH,Dv,nn); ap=LL/(HH-Dv+Dv/nn)
    print(Dv,1/ex,1/ap)
# D>H: 窓（空気側）での角 = asin(n sin(atan(L/H)))
a=np.arctan(LL/HH); print('above:',1/np.arcsin(nn*np.sin(a)), HH/(nn*LL))
# (4) 眼の高さ h だけ変えた場合：L/θ = h + D/n -> 2測定の差は h の差だけ
h1,h2=sp.symbols('h1 h2',positive=True)
t1=L/(h1+D/n); t2=L/(h2+D/n)
print(sp.simplify(L/t1-L/t2))

# 登録した答えとの照合
_al,_np,_D0,_h=sp.symbols("alpha n' D_0 h",positive=True)
_a1=sp.solve(sp.Eq(D*_al+(H-D)*n*_al,L),_al)[0]; _th1=n*_a1    # 液中の角 α、空気中 nα（小さい角のスネルの法則）
_a2=sp.solve(sp.Eq(H*_al,L),_al)[0]; _th2=n*_a2                # 窓まで液体、窓で屈折して空気へ
_so=sp.solve([sp.Eq((1/_th1).subs(D,0),40),sp.Eq((1/_th1).subs(D,sp.Rational(3,10)),sp.Rational(65,2)),sp.Eq(1/_th2,30)],[n,H,L],dict=True); assert len(_so)==1
_r3=lambda z: float(f'{float(z):.3g}'); _n3,_H3,_L3=[_so[0][q] for q in (n,H,L)]
_m=sp.simplify(L/_th1.subs({H:_h,D:_D0,n:_np}))                # (4) 眼の高さ h での L/θ
_vs=[{L:.013,H:.47,D:.21,n:1.41,_np:1.38,_D0:.17,_h:.36},{L:.007,H:.83,D:.64,n:1.27,_np:1.61,_D0:.29,_h:.58}]
_tab=[('1 theta',_th1,L/(H-D+D/n),_vs), ('2 theta',_th2,n*L/H,_vs), ('3 n',_r3(_n3),1.33,[{}]), ('3 H',_r3(_H3),0.400,[{}]), ('3 L',_r3(_L3),1.00e-2,[{}]),
      ('4 L/theta',_m,_h-_D0*(1-1/_np),_vs)]
for _n,_c,_w,_vv in _tab:                                      # 名前、計算、答え、値の組
    for _s in _vv:
        _p,_q=float(sp.sympify(_c).subs(_s)),float(sp.sympify(_w).subs(_s)); assert abs(_p-_q)<=1e-9*abs(_q), _n
assert sp.simplify(sp.limit(_th1,D,H)-_th2)==0                 # D=H で連続
# (4) h を変えた2回の測定で、n', D0 についてのヤコビ行列の階数は1。h-L/θ は h によらない
_h2=sp.symbols('h2',positive=True); _J=sp.Matrix([_m,_m.subs(_h,_h2)]).jacobian([_np,_D0])
assert sp.simplify(_J.det())==0 and _J.subs(_vs[0]).rank()==1 and sp.simplify(sp.diff(_h-_m,_h))==0
# 厳密な光線追跡：目盛り板を小さくすると近軸の式に近づく（ずれは L^2 の程度）
for _s in _vs:
    for _k,_t in ((1,3e-3),(.01,3e-7)):
        _Lv=_s[L]*_k; _q={**_s,L:_Lv}
        assert abs(exact_theta(_Lv,_s[H],_s[D],_s[n])/float(_th1.subs(_q))-1)<_t
        assert abs(np.arcsin(_s[n]*np.sin(np.arctan(_Lv/_s[H])))/float(_th2.subs(_q))-1)<_t
# n'(D0) を変えても浮き上がりが同じなら、厳密な計算でも（小さい角の範囲で）視角は同じ
for _hv in (.4,.6,.9): assert abs(exact_theta(1e-4,_hv,.2,4/3)/exact_theta(1e-4,_hv,.15,1.5)-1)<1e-6
print('PHY-OPT-012：答えの式',len(_tab),'個と一致')
