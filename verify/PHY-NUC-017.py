# J148-2 検証: 2種のウラン同位体の存在比・放射能比の時間変化
import sympy as sp, numpy as np
T5,T8=0.704,4.47   # 10^9 年
r0=0.0073
Teff=T5*T8/(T8-T5); print('ratio half-life (Gyr)=',Teff)
D=1/T5-1/T8; print('Delta=',D)
t_oklo=np.log2(0.030/r0)/D; print('t(3.0%)=',t_oklo)
A_now=r0*T8/T5; print('activity ratio now=',A_now)
t_eq=np.log2(T5/(T8*r0))/D; print('t(A equal)=',t_eq)
# 常用対数での手計算
l2,l3,l73,l704,l447=0.301,0.477,0.863,0.848,0.650
print('hand t_oklo=',((l3-2)-(l73-3))/l2/D, ' hand t_eq=',((l704+8)-(l447+9)-(l73-3))/l2/D)
# 直接シミュレーション: 現在 N8=1, N5=r0 から過去へ
t=np.linspace(0,4,400001)
N5=r0*2**(t/T5); N8=2**(t/T8)
print('sim t(3%)=',t[np.argmax(N5/N8>=0.030)],' sim t(Aeq)=',t[np.argmax(N5/T5>=N8/T8)])
t_s=sp.symbols('t'); print(sp.simplify(sp.Symbol('r0')*2**(t_s/sp.Symbol('T5'))/2**(t_s/sp.Symbol('T8'))))

# 登録した答えとの照合（採点欄が無いので、答えの tex の式・数値を表にして比べる）
from scipy.optimize import brentq
_sig=lambda x,n: float(f'{float(x):.{n-1}e}')                # 有効数字 n 桁に丸める
_r,_T5,_T8,_t=sp.symbols('r_0 T_235 T_238 t',positive=True)
_ratio=_r*sp.exp(sp.log(2)/_T5*_t)/sp.exp(sp.log(2)/_T8*_t)  # 崩壊定数 log2/T で過去へさかのぼる
_k=sp.simplify(sp.diff(sp.log(_ratio),_t))                   # 比の減る割合。半減期は log2/_k
_vals=[{_r:.013,_T5:.83,_T8:3.9,_t:1.37}, {_r:.21,_T5:1.7,_T8:2.6,_t:.58}]
_q={_r:7.3e-3,_T5:7.04e8,_T8:4.47e9}                         # 問題文の値
_f=lambda t: float(_ratio.subs(_q).subs(_t,t)); _act=lambda t: _f(t)*_q[_T8]/_q[_T5]     # 原子数の比、放射能の比
_t2=brentq(lambda t:_f(t)-3.0e-2,0,1e10); _t4=brentq(lambda t:_act(t)-1,0,1e10)
_tex=[('1 比',_ratio,_r*2**(_t*(1/_T5-1/_T8)),0), ("1 T'",sp.log(2)/_k,_T5*_T8/(_T8-_T5),0), ("1 T' 数値",(sp.log(2)/_k).subs(_q),8.4e8,2),
      ('2',_t2,1.7e9,2), ('3',_act(0),4.6e-2,2), ('4',_t4,3.7e9,2)]
for _n,_c,_a,_d in _tex:                 # 名前、計算、答え、有効数字の桁（0 は式）
    for _s in _vals:
        _x,_y=float(sp.sympify(_c).subs(_s)),float(sp.sympify(_a).subs(_s))
        assert abs((_sig(_x,_d) if _d else _x)-_y)<=1e-9*abs(_y), (_n,_x,_y)
assert all(_f(t)>=3.0e-2 for t in np.linspace(_t2*(1+1e-9),4.5e9,200)) and all(_f(t)<3.0e-2 for t in np.linspace(0,_t2*(1-1e-9),200))   # 条件を満たす最後の時点
_ht=((l3-2)-(l73-3))/l2/D; _he=((l704+8)-(l447+9)-(l73-3))/l2/D      # 与えられた対数の値で計算しても同じ
assert _sig(_ht,2)==1.7 and _sig(_he,2)==3.7
assert abs(t[np.argmax(N5/N8>=0.030)]*1e9-_t2)<2e4 and abs(t[np.argmax(N5/T5>=N8/T8)]*1e9-_t4)<2e4
print('PHY-NUC-017：答えの式・数値',len(_tex),'個と一致',_t2,_act(0),_t4)
