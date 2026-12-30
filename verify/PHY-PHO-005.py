# P81-1: 接触電位差を含む光電管．エネルギー準位モデルから独立に導出し，数値データを照合
import sympy as sp
e,h,nu,V,WA,WC=sp.symbols('e h nu V W_A W_C',positive=True)
# 基準準位: C の基準準位 0, A の基準準位 -eV．表面直外の静止電子のエネルギー
EvC=WC; EvA=-e*V+WA
# 電位 φ = -(エネルギー)/e → φA-φC
dphi=sp.simplify(-(EvA-EvC)/e); print('phiA-phiC =',dphi)
# 最大エネルギー電子: エネルギー hnu (基準0からの) が EvA 以上なら到達
Vstop=sp.solve(sp.Eq(h*nu,EvA),V)[0]; print('V at cutoff =',sp.simplify(Vstop))  # = (WA-h nu)/e → V0=(h nu-WA)/e
Vsat=sp.solve(sp.Eq(EvA,EvC),V)[0]; print('V sat =',Vsat)
print('width =',sp.simplify(Vsat-Vstop))
# 数値: ν1=1.20e15: 開始 -0.45 V, ν2=0.90e15: 開始 +0.79 V, 飽和 2.20 V
ee=1.6e-19
h_num=ee*(0.79-(-0.45))/(1.20e15-0.90e15); print('h=',h_num)
WA_num=(h_num*1.20e15-ee*0.45)/ee; print('WA[eV]=',WA_num)
WC_num=WA_num-2.20; print('WC[eV]=',WC_num)
print('nu_min=',WC_num*ee/h_num)
# 別法: ν2 側から WA
print('WA from nu2 =',(h_num*0.90e15+ee*0.79)/ee)
# モンテカルロ: 平行平板, 等方放出, 運動エネルギー一様 0..Kmax の電子 → 到達条件 法線成分 ≥ e(φC-φA)
import numpy as np
rng=np.random.default_rng(0); hnu=6.6e-34*1.2e15/ee; Kmax=hnu-2.3; WAv=4.5; WCv=2.3
K=rng.uniform(0,Kmax,200000); ct=np.sqrt(rng.uniform(0,1,200000)) # 余弦則で方向
Kn=K*ct**2
for Vv in [-0.46,-0.44,0.0,2.19,2.21]:
    barrier=-(Vv+(WCv-WAv))  # e(φC-φA) in eV
    print(Vv, np.mean(Kn>=barrier))

# ---- new (5): photocell energy bookkeeping, EMF independent of W_K ----
EmaxStored=sp.simplify(-e*Vstop)   # -eV at cutoff
print('max stored energy per electron =',EmaxStored,'  unrecovered =',sp.simplify(h*nu-EmaxStored))
# electron at A vacuum level at cutoff has energy hnu (KE 0); drops to A Fermi level -eV -> releases:
Vc=Vstop
print('energy released entering anode =',sp.simplify(h*nu-(-e*Vc)))
print('d(EMF)/dW_C =',sp.diff(-Vstop,WC),'  d(EMF)/dW_A =',sp.diff(-Vstop,WA))
# Monte Carlo: EMF (largest -V with nonzero current) for two cathodes with same anode
for WCv_ in [2.3,1.5]:
    Kmax_=hnu-WCv_   # fastest electron emitted normally carries KE Kmax_ toward the anode
    Vfirst=-Kmax_-(WCv_-WAv)   # lowest V at which the most energetic normal emission still reaches anode
    print(' W_C=%.1f eV: current starts at V=%.3f  (expected -(hnu-W_A)=%.3f)'%(WCv_,Vfirst,-(hnu-WAv)))

# 登録した答えとの照合（光電子を一様な電場の中で飛ばし、届くかどうかの境目を探す。K の基準準位を 0 とする）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
_UK=lambda s,U: s['W_K']                                # 表面のすぐ外で静止した電子のエネルギー（イ）
_UP=lambda s,U: -s['e']*U+s['W_P']                      # P の基準準位は −eV（ア）
_dphi=lambda s,U: (_UP(s,U)-_UK(s,U))/(-s['e'])         # 位置エネルギー −eφ から
def _hit(s,U,K0,ct):                                    # 間隔 1、質量 1。x''=eΔφ、初速の垂直成分 √(2K0)·cosθ で x=1 に届くか
    v0=np.sqrt(2*K0)*ct; ac=s['e']*_dphi(s,U); return np.where(ac>=0,v0>0,v0**2+2*ac>=0)
_ct=np.linspace(1e-6,1,60)[None,:]; _fr=np.linspace(1e-9,1,60)[:,None]        # 向きと、最大値に対する運動エネルギーの割合
_rate=lambda s,U: _hit(s,U,_fr*(s['h']*s['nu']-s['W_K']),_ct).mean()
def _edge(f,a,b):                                       # f が偽→真になる境目（二分法）
    assert not f(a) and f(b)
    for _ in range(80): a,b=(a,(a+b)/2) if f((a+b)/2) else ((a+b)/2,b)
    return b
_V0=lambda s:-_edge(lambda U:_rate(s,U)>0,-60,60)       # 流れ始め
_V1=lambda s:_edge(lambda U:_rate(s,U)==1,-60,60)       # 飽和
_sto=lambda s:s['e']*_V0(s)                             # 電流が流れる範囲での −eV の最大
def _lost(s):                                           # P のすぐ外に着いた電子が P の基準準位に落ちるときに出すエネルギー
    U=-_V0(s); E=s['h']*s['nu']; assert abs(E-_UP(s,U))<1e-6*E; return E-(-s['e']*U)
_sets=[dict(h=1.3,nu=4.1,W_K=.9,W_P=2.3,e=.7,V=-.61),dict(h=.8,nu=3.7,W_K=1.1,W_P=1.7,e=1.6,V=.83)]
for s in _sets:                                         # W_K を変えても V0 は同じ、W_P を下げると大きくなる
    assert abs(_V0({**s,'W_K':.6*s['W_K']})-_V0(s))<1e-9 and _V0({**s,'W_P':.9*s['W_P']})>_V0(s)
# (4) 流れ始め −V0 と飽和 V1 の測定値から（未知数 h, W_P, W_K。エネルギーは eV、h は eV·s）
_n1,_n2,_q=1.20e15,.90e15,1.6e-19
_h,_WP=np.linalg.solve([[_n1,-1],[_n2,-1]],[.45,-.79])
_WK=brentq(lambda w:_V1(dict(h=_h,nu=_n1,W_K=w,W_P=_WP,e=1))-2.20,.5,4)
for _n,_v in ((_n1,-.45),(_n2,.79)): assert abs(-_V0(dict(h=_h,nu=_n,W_K=_WK,W_P=_WP,e=1))-_v)<1e-6   # 測定値に戻る
_r2=lambda z: float(f'{z:.1e}'); _hr=_r2(_h*_q)
_wp=[_hr*_n1/_q-.45,_hr*_n2/_q+.79]; assert all(_r2(z)==_r2(_WP) and _r2(z-2.20)==_r2(_WK) for z in _wp)   # h を丸めてから使っても同じ
check(__file__,[('1','電位',lambda s:_dphi(s,s['V'])),('2','V_0',_V0),('3','V_1',_V1),('4','W_P',_r2(_WP)),('4','W_K',_r2(_WK)),
                ('5','(i) 最大値',_sto),('5','(i) 渡らない分',_lost)],vals=_sets)
_tex=[('4 h',lambda s:_hr,lambda s:6.6e-34),('5 接触電位差',lambda s:s['V']-_dphi(s,s['V']),lambda s:(s['W_P']-s['W_K'])/s['e']),
      ('5 起電力',_V0,lambda s:(s['h']*s['nu']-s['W_P'])/s['e'])]
for _m,_c,_f in _tex:                                   # 名前、計算、答え
    for s in _sets: assert abs(_f(s)/_c(s)-1)<1e-6,_m
print('丸める前 h, W_P, W_K：',_h*_q,_WP,_WK); print('PHY-PHO-005：記述の式',len(_tex),'個と一致')
