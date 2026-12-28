# P85-1: モーズリーの法則（遮蔽）と電子捕獲後のX線・ニュートリノ
import numpy as np
from scipy.optimize import brentq
ER=13.6
E22=4.50e3; E40=15.51e3
# E = k (Z-σ)^2 として2点から σ, k
r=np.sqrt(E40/E22); s=(40-r*22)/(1-r); k=E22/(22-s)**2
print('sigma',s,'k',k,'3/4 ER',0.75*ER)
# σ=1, k=3/4 ER と仮定したときの再現
print([0.75*ER*(Z-1)**2 for Z in (22,40)])
# 6.40 keV の X線
Zx=1+np.sqrt(6400/(0.75*ER)); print('Z emitter',Zx)
Zx2=s+np.sqrt(6400/k); print('Z emitter (fitted)',Zx2)
# ニュートリノ
Q=836.0; Eex=136.5; BK=7.1
Enu=Q-Eex-BK; print('Enu keV',Enu)
Mc2=57*931.5e3  # keV
print('recoil eV',Enu**2/(2*Mc2)*1e3)
# K捕獲の条件 Q-E*>BK ; 最小 Q
print('Qmin for K capture',Eex+BK)
# 遮蔽なしだと誤認する Z
print('Z w/o screening',np.sqrt(6400/(0.75*ER)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
import sympy as sp
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
def _cmp(tab):                           # 記述欄の式・数値：名前、計算、答え、値の組
    for nm,c,w,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_)), nm
_rd=lambda x,k: float(f'{float(x):.{k-1}e}')                                    # 有効数字 k 桁に丸める
_m,_e,_k0,_h,_n,_Zs,_r,_v=sp.symbols('m e k_0 h n Z_s r v',positive=True); _Z,_sg,_ERs=sp.symbols('Z sigma E_R',positive=True)
_so=sp.solve([sp.Eq(_m*_v**2/_r,_k0*_Zs*_e**2/_r**2),sp.Eq(_m*_v*_r,_n*_h/(2*sp.pi))],[_r,_v],dict=True)[0]
_En=sp.simplify((_m*_v**2/2-_k0*_Zs*_e**2/_r).subs(_so)); _u=sp.simplify(_En/-_En.subs({_Zs:1,_n:1}))   # 準位（水素の |E_1|=E_R 単位）
_Eka=_ERs*(_u.subs(_n,2)-_u.subs(_n,1)).subs(_Zs,_Z-_sg)
_f=lambda z,sg_: float(_Eka.subs({_ERs:13.6,_Z:z,_sg:sg_}))
# (2) √E が Z の1次式になることから、直線の傾きと切片
_sl=(np.sqrt(15510)-np.sqrt(4500))/18; _k=_sl**2; _s0=22-np.sqrt(4500)/_sl
# (3) 総当たりで 6.40 keV に最も近い Z
_near=lambda sg_: min(range(2,100),key=lambda z:abs(_f(z,sg_)-6400))
_Zd=_near(1); _Zw=_near(0); print('6.40 keV に最も近い Z',_Zd,_f(_Zd,1),' 遮蔽なし',_Zw,_f(_Zw,0))
# (4) 反跳も入れたエネルギーと運動量の保存（質量は A=57 程度とした目安、keV）
_Mc=57*931.5e3; _Ev=brentq(lambda q:q+q*q/(2*_Mc)-(836-136.5-7.1),1,836); print('ニュートリノ 反跳なし',836-136.5-7.1,' 反跳あり',_Ev)
check(__file__, [('1','E',_Eka), ('2','k',_rd(_k,2)), ('3','X線を出した原子の原子番号',_Zd), ('3','親の原子番号',_Zd+1), ('3','誤認する原子番号',_Zw), ('4','ニュートリノのエネルギー',_rd(836-136.5-7.1,3))],
      vals=[{_ERs:13.6,_Z:31,_sg:1.3},{_ERs:7.7,_Z:17,_sg:.6}])
assert _rd(_Ev,3)==_rd(836-136.5-7.1,3)
_Qm=brentq(lambda q:q-136.5-7.1,0,836)                                    # ニュートリノのエネルギーが 0 になる Q
_tab=[('2 sigma',_rd(_s0,2),.98,[{}]), ('2 sigma（小数第1位）',round(_s0,1),1.0,[{}]), ('2 k',_rd(_k,2),10,[{}]), ('2 3/4 E_R',_f(2,1),10.2,[{}]), ('5 Q の境',_Qm,143.6,[{}])]
_cmp(_tab)
assert abs(_k/_f(2,1)-1)<.01                                              # k と 3E_R/4 がほぼ一致
assert 13.6*26**2*(1/4)<6400                                              # L 殻の空孔に伴う X線は、遮蔽なしで大きめに見ても Kα より低い
print('PHY-NUC-011：答えの式',len(_tab),'個と一致')
