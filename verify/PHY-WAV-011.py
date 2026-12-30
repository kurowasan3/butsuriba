# T20133-1 : 2層の板を伝わる縦波・横波の先頭波（屈折波）による走時と逆問題
import numpy as np, sympy as sp
from scipy.optimize import minimize_scalar
VA,VB,k,h=3.0,7.8,sp.Rational(39,25),12.0   # mm/us, mm
VBs=VB/float(k)
print('VB/k =',VBs,'> VA')
# 先頭波: フェルマーの原理で経路 (斜めに下りる→境界を速さcで→斜めに上る) の時間最小を数値で
def t_head(x,c):
    T=lambda u: 2*np.hypot(h,u)/VA+(x-2*u)/c
    r=minimize_scalar(T,bounds=(0,x/2),method='bounded'); return r.fun,r.x
for c,name in [(VB,'P'),(VBs,'S')]:
    for x in [60,100]:
        tn,u=t_head(x,c); th=x/c+2*h*np.sqrt(1/VA**2-1/c**2)
        print(name,'x=',x,' num %.5f th %.5f  sin(alpha)=%.4f VA/c=%.4f'%(tn,th,u/np.hypot(h,u),VA/c))
# 切片と最小距離
for c,name in [(VB,'P'),(VBs,'S')]:
    sa=VA/c; tau=2*h*np.sqrt(1/VA**2-1/c**2); xmin=2*h*sa/np.sqrt(1-sa**2)
    print(name,' intercept %.4f us  xmin %.4f mm'%(tau,xmin))
# 逆問題: 傾き1/7.8, 切片7.4 から h
hh=sp.symbols('h',positive=True)
print('h from data:',[sp.N(z) for z in sp.solve(sp.Eq(2*hh*sp.sqrt(sp.Rational(1,9)-sp.Rational(25,1521)),sp.Rational(37,5)),hh)])
# 初動（最初に届く波）
xs=np.linspace(0.1,300,30000)
ta=xs/VA
tb=np.where(xs>=10,xs/VB+2*h*np.sqrt(1/VA**2-1/VB**2),np.inf); tc=np.where(xs>=18,xs/VBs+6.4,np.inf)
first=np.argmin(np.vstack([ta,tb,tc]),axis=0)
ch=np.where(np.diff(first)!=0)[0]
print('first-arrival switches at x=',xs[ch],' kinds',first[ch],first[ch+1],' c ever first?',(first==2).any())
# 反射縦波 2√(h²+(x/2)²)/VA は直接波より常に遅い
print('reflected never first:',np.all(2*np.hypot(h,xs/2)/VA>ta))
# 横波の屈折角の確認（境界に沿った波面の交線の速さ）
a=sp.symbols('alpha'); print('sin phi\' =',sp.simplify((VBs)*sp.sin(a)/VA),' sin theta\'=',sp.sin(a)/k)

# 登録した答えとの照合（所要時間の最小〔波面が最初に届く時刻〕だけから角・時刻・範囲を出す。屈折の法則や先頭波の公式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
_D=1e9
def _dir(sl,v):                                # 境界の点 q が時刻 sl*q に出す素元波（速さ v）が、深さ1の点に最初に届くときの向きの sin。None は出ていく波が無い
    f=lambda D:sl-D/(v*np.hypot(D,1.))         # D＝境界に沿ったずれ。所要時間 sl*(X-D)+√(D²+1)/v の微分（の符号を変えたもの）
    if f(_D)>0: return None
    D=brentq(f,0,_D,xtol=1e-14,rtol=1e-14); return D/np.hypot(D,1.)
def _crit(va,v):                               # 屈折波が無くなる境目の入射角の sin（二分法）
    lo,hi=0.,1.
    for _ in range(60):
        m=(lo+hi)/2; lo,hi=(lo,m) if _dir(m/va,v) is None else (m,hi)
    return lo
def _head(x_,va,c_,h_):                        # 斜めに下り（横に p）、境界を速さ c で進み、斜めに上る（横に q）波。(時刻, sinα_c, 届き始める x)
    f=lambda p:p/(va*np.hypot(p,h_))-1/c_; p=brentq(f,0,1e6*h_,xtol=1e-14,rtol=1e-14)
    T=lambda p,q:(np.hypot(p,h_)+np.hypot(q,h_))/va+(x_-p-q)/c_
    for a_,b_ in ((.99,1),(1,1.01),(1.02,.98)): assert T(p*a_,p*b_)>T(p,p)         # 下りと上りを別々に動かしても最小
    return T(p,p),p/np.hypot(p,h_),2*p
_sets=[dict(alpha=.23,V_A=2.7,V_B=8.3,k=1.71,c=5.9,h=4.3,x=31.),dict(alpha=.31,V_A=1.9,V_B=4.6,k=1.37,c=2.8,h=.77,x=9.)]
assert all(s['V_B']/s['k']>s['V_A'] and s['c']>s['V_A'] for s in _sets)
_sl=lambda s:np.sin(s['alpha'])/s['V_A']
# (4) 測定値：傾きの逆数 3.0・7.8・5.0、切片 7.4。原点を通る (a) が直接波、速い方の (b) が縦波、遅い方の (c) が横波
_va,_vb,_vs,_t0=3.0,7.8,5.0,7.4
_ic=lambda c_,h_:_head(200.,_va,c_,h_)[0]-200/c_                                 # t 切片
_h=brentq(lambda v:_ic(_vb,v)-_t0,1,50,xtol=1e-13); _k=_vb/_vs; _xb,_xc=_head(200.,_va,_vb,_h)[2],_head(200.,_va,_vs,_h)[2]
_t=lambda x_,h_:(x_/_va, x_/_vb+_ic(_vb,h_) if x_>=_head(200.,_va,_vb,h_)[2] else np.inf, x_/_vs+_ic(_vs,h_) if x_>=_head(200.,_va,_vs,h_)[2] else np.inf, 2*np.hypot(h_,x_/2)/_va)
_xsw=[]
for h_ in (_h,12.):                            # (5) x を走査して最初に届く波を選ぶ（反射波も入れる）。h は丸めない値と丸めた値の両方
    _xx=np.linspace(.05,400,8000); _ii,_i3=(_ic(_vb,h_),_ic(_vs,h_)),(_head(200.,_va,_vb,h_)[2],_head(200.,_va,_vs,h_)[2])
    _tt=np.array([_xx/_va,np.where(_xx>=_i3[0],_xx/_vb+_ii[0],np.inf),np.where(_xx>=_i3[1],_xx/_vs+_ii[1],np.inf),2*np.hypot(h_,_xx/2)/_va]); _f=_tt.argmin(0)
    assert set(_f)=={0,1} and np.sum(np.diff(_f)!=0)==1 and _f[0]==0             # (a)→(b) の1回だけ。(c) と反射波は初動にならない
    _j=int(np.argmax(_f==1)); _xsw.append(brentq(lambda x_:_t(x_,h_)[0]-_t(x_,h_)[1],_xx[_j-1],_xx[_j]))
_2=lambda v:float('%.2g'%v)
check(__file__, [('1',"sin(φ')",lambda s:_dir(_sl(s),s['V_B']/s['k'])),('1',"sin(θ')",lambda s:_dir(_sl(s),s['V_A']/s['k'])),
                 ('2','sin(α_P)',lambda s:_crit(s['V_A'],s['V_B'])),('2','sin(α_S)',lambda s:_crit(s['V_A'],s['V_B']/s['k'])),
                 ('3','sin(α_c)',lambda s:_head(s['x'],s['V_A'],s['c'],s['h'])[1]),('4','k',_2(_k)),('4','h',_2(_h)),
                 ('4','（b）が検出され始める x',_2(_xb)),('4','（c）が検出され始める x',_2(_xc)),('5','初動が入れかわる x',_2(_xsw[0]))], vals=_sets)
for k_ in (1.01,1.3,1.7,2.5): assert _crit(3.,7.8/k_)>_crit(3.,7.8)               # (2) α_S の方が大きい
assert _dir(.5/3,7.8) is None and _dir(.5/3,5.) is not None and _dir(.7/3,5.) is None   # α_P<α<α_S では横波だけ、α>α_S では何も屈折しない
_tex=[]
for s in _sets:
    x_,a_,c_,h_=s['x'],s['V_A'],s['c'],s['h']; t_,sn,xm=_head(x_,a_,c_,h_); assert x_>xm
    _tex+=[('3 t',t_,x_/c_+2*h_*np.sqrt(1/a_**2-1/c_**2),1e-9),('3 x の下限（tan の形）',xm,2*h_*np.tan(np.arcsin(a_/c_)),1e-9),('3 x の下限',xm,2*h_*a_/np.sqrt(c_**2-a_**2),1e-9)]
_x2=lambda i,j,h_:brentq(lambda x_:(x_/_va if i==0 else x_/_vb+_ic(_vb,h_))-(x_/_vs+_ic(_vs,h_)),0,200)
_s1,_s2=_head(200.,_va,_vb,1.),_head(200.,_va,_vs,1.)
_tex+=[('4 V_A',_2(_va*1e3),3.0e3,1e-9),('4 V_B',_2(_vb*1e3),7.8e3,1e-9),('4 k',_k,1.56,1e-9),('4 (c) の切片',_2(_ic(_vs,_h)),6.4,1e-9),('4 h の途中の値',round(_h,1),12.0,1e-9),
       ('4 (b) の切片の係数',_ic(_vb,1.)/2,4/13,1e-9),('4 (c) の切片の係数',_ic(_vs,1.)/2,4/15,1e-9),('4 sinα_P',_s1[1],5/13,1e-9),('4 tanα_P',_s1[2]/2,5/12,1e-9),('4 sinα_S',_s2[1],3/5,1e-9),('4 tanα_S',_s2[2]/2,3/4,1e-9),
       ('5 (a)(c) の交点',_2(_x2(0,2,_h)),48,1e-9),('5 (b)(c) の交点（解説の「およそ14」。丸めた切片 7.4 と 6.4 で）',brentq(lambda x_:x_/_vb+_t0-x_/_vs-_2(_ic(_vs,_h)),0,99),13.9,.05/13.9)]
for _n,_p,_a,_e in _tex: assert abs(_p-_a)<=_e*abs(_a),(_n,_p,_a)
assert round(_x2(1,2,_h),1)==round(_x2(1,2,12.),1)==13.7                          # 切片を丸めなければ 13.7（丸めた切片の差で出すと 13.9。解説は「およそ14」とし、18 より小さい結論は同じ）
print('丸める前：k =',_k,' h =',_h,' (b) x≧',_xb,' (c) x≧',_xc,' (c) の切片 =',_ic(_vs,_h),' 初動の入れかわり x =',_xsw[0],'（h=12 なら',_xsw[1],'）  交点 (a)(c)',_x2(0,2,_h),' (b)(c)',_x2(1,2,_h))
print('PHY-WAV-011：記述・解説の式と数値',len(_tex),'個と一致')
