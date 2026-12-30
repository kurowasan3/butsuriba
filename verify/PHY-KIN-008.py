# J002-1 検証：反応の遅れとブレーキ性能の違う2台の車の最小車間距離（場合分け）
import sympy as sp, numpy as np
V,tau,aA,aB,t=sp.symbols('V tau a_A a_B t',positive=True)
# 一般式
Dfinal=V*tau+V**2/(2*aB)-V**2/(2*aA)
Dmid=aA*aB*tau**2/(2*(aB-aA))
tstar=aB*tau/(aB-aA)
aBc=sp.solve(sp.Eq(tstar,V/aA),aB); print('boundary aB =',aBc)
# 境界で2式一致するか
print('Dmid-Dfinal at boundary:',sp.simplify((Dmid-Dfinal).subs(aB,aBc[0])))
num={V:25,tau:1,aA:6}
print('boundary numeric',sp.N(aBc[0].subs(num)))
print('aB=5 Dfinal',sp.N(Dfinal.subs(num).subs(aB,5)))
print('aB=6 Dfinal',sp.N(Dfinal.subs(num).subs(aB,6)))
print('aB=9 Dmid',sp.N(Dmid.subs(num).subs(aB,9)),' Dfinal',sp.N(Dfinal.subs(num).subs(aB,9)))
# 数値：位置を時刻で細かく計算して最小の (xA - xB) を求める（初期車間 0 とし，必要な D = -min）
def need(Vn,taun,aAn,aBn):
    ts=np.linspace(0,30,3000001)
    vA=np.maximum(Vn-aAn*ts,0); 
    xA=np.where(ts<Vn/aAn, Vn*ts-0.5*aAn*ts**2, Vn**2/(2*aAn))
    tb=np.maximum(ts-taun,0)
    xB=np.where(ts<taun, Vn*ts, Vn*taun+np.where(tb<Vn/aBn, Vn*tb-0.5*aBn*tb**2, Vn**2/(2*aBn)))
    gap=xA-xB; i=gap.argmin(); return -gap[i], ts[i]
for aBn in [5,6,7.5,7.9,8.5,9,12]:
    print('aB=',aBn,' numeric need, t_at =',need(25,1,6,aBn))
# V 依存性：aB=9 で V を変える
for Vn in [20,25,30]:
    print('V=',Vn,' aB=9 need',need(Vn,1,6,9), ' boundary aB',Vn*6/(Vn-6))

# 登録した答えとの照合（2台の速度を時刻で追い、縮んだ車間の最大を探す。停止距離の差や三角形の面積の式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
def _car(t_,V_,a_,d_):                         # d_ だけ遅れて減速 a_ を始める車の (速度, 位置)。止まったらそのまま
    b_=np.clip(t_-d_,0,V_/a_); return V_-a_*b_,V_*np.minimum(t_,d_)+V_*b_-a_*b_*b_/2
def _near(V_,d_,A_,B_):                        # (縮んだ車間の最大, その時刻)。同じ値が続くときは最初の時刻
    lo,hi=0.,d_+V_/min(A_,B_)+1.
    for _ in range(7):                         # 走査の幅をせばめる
        t_=np.linspace(lo,hi,4001); c_=_car(t_,V_,B_,d_)[1]-_car(t_,V_,A_,0)[1]; i=int(np.argmax(c_)); lo,hi=t_[max(i-2,0)],t_[min(i+2,4000)]
    return c_[i],t_[i]
def _meetv(V_,d_,A_,B_):                       # ブレーキ中の2台の速度が等しくなる時刻（B が動き続けるとして）
    return brentq(lambda t_:(V_-B_*(t_-d_))-(V_-A_*t_),d_,1e7,xtol=1e-12)
def _ac(V_,d_,A_): return brentq(lambda B_:V_-A_*_meetv(V_,d_,A_,B_),A_*1.0001,A_*1e3,xtol=1e-12)   # その時刻に A がちょうど止まる a_B
_n1,_n2,_nc=_near(25.,1.,6.,5.),_near(25.,1.,6.,9.),_ac(25.,1.,6.)
_sets=[dict(V=17.,tau=1.3,a_A=5.3,a_B=7.1),dict(V=23.,tau=.9,a_A=6.7,a_B=8.2)]                      # どちらも a_A<a_B<a_c
_a=lambda s:(s['tau'],s['a_A'],s['a_B'])
assert all(s['a_A']<s['a_B']<_ac(s['V'],s['tau'],s['a_A']) and s['a_B']>_ac(12*s['V'],s['tau'],s['a_A']) for s in _sets)
check(__file__, [('1','D の最小値',float('%.2g'%_n1[0])),('2','D の最小値',round(_n2[0],1)),('2','最も近づく時刻',round(_n2[1],1)),
                 ('3','D_min（a_B が a_c 以上）',lambda s:_near(12*s['V'],*_a(s))[0]),       # V を大きくして a_B≧a_c の側に入れる（答えは V によらない）
                 ('3','D_min（a_B が a_c 未満）',lambda s:_near(s['V'],*_a(s))[0]),
                 ('3','a_c',lambda s:_ac(s['V'],s['tau'],s['a_A'])),('3','a_c の値',round(_nc,1))], vals=_sets)
for B_ in np.arange(6.05,14,.05):              # (3) a_B を走査：a_c 以上でだけ、V を増やしても D_min が変わらない
    same=abs(_near(25.,1.,6.,B_)[0]-_near(27.,1.,6.,B_)[0])<1e-7; assert same==(B_>=_nc),B_
assert abs(_near(25.,1.,6.,_nc)[0]-_near(27.,1.,6.,_nc)[0])<1e-7                 # ちょうど a_c でも V によらない（等号は「以上」の側）
for B_ in (5.,7.5,9.):                         # 最接近のとき相対速度は 0（D=D_min では触れるだけで、ぶつからない）
    t_=_near(25.,1.,6.,B_)[1]; assert abs(_car(t_,25.,B_,1.)[0]-_car(t_,25.,6.,0)[0])<2e-3
for B_ in (7.,20.,200.): assert _near(5.,1.,6.,B_)[0]<_near(5.5,1.,6.,B_)[0]-1e-3   # V≦a_A τ だと a_c は無い（いつも V による）
_stop=lambda a_,d_:float(_car(1e3,25.,a_,d_)[1])
_tex=[('1 B の空走',25.*1.,25,0),('1 B の制動距離',_stop(5.,0),62.5,1),('1 A の制動距離',_stop(6.,0),52.1,1),('2 B の制動距離',_stop(9.,0),34.7,1),
      ('2 停止距離の差',_stop(9.,1.)-_stop(6.,0),7.6,1),('A が止まる時刻',brentq(lambda t_:25-6*t_,0,9),4.17,2),('図 B が止まる時刻',1+brentq(lambda t_:25-9*t_,0,9),3.8,1)]
for _n,_p,_q,_k in _tex: assert round(_p,_k)==_q,(_n,_p,_q)
print('丸める前：(1)',_n1[0],' (2)',_n2,' a_c =',_nc)
print('PHY-KIN-008：解説・図の数値',len(_tex),'個と一致')
