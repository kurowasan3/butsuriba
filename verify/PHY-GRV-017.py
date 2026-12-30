# Q109-1: two-layer planet g(r)
import sympy as sp, numpy as np
r,R,k,G,rho=sp.symbols('r R k G rho2',positive=True)
a=R/2
Mc=sp.Rational(4,3)*sp.pi*k*rho*a**3
gm=G*(Mc+sp.Rational(4,3)*sp.pi*rho*(r**3-a**3))/r**2   # mantle a<r<R
gR=gm.subs(r,R); ga=gm.subs(r,a)
print('g(a)/g(R)=',sp.simplify(ga/gR))
print('dg/dr at R:',sp.factor(sp.simplify(sp.diff(gm,r).subs(r,R))))
rs=sp.solve(sp.diff(gm,r),r); print('stationary r',rs)
# k=3
g3=gm.subs(k,3); rstar=(4)**sp.Rational(1,3)*R/2
print('r*/R',float(rstar/R),' 1-r*/R',float(1-rstar/R))
print('gmin/gR',sp.nsimplify(sp.simplify(g3.subs(r,rstar)/g3.subs(r,R))), float(g3.subs(r,rstar)/g3.subs(r,R)))
print('g(a)/gR k=3',sp.simplify(ga.subs(k,3)/gR.subs(k,3)))
# (1) general: surface shell density rho_s, mean rho_bar: dg/dd at surface
rs_,rb,d=sp.symbols('rho_s rho_bar d',positive=True)
gd=G*(sp.Rational(4,3)*sp.pi*rb*R**3-4*sp.pi*rs_*R**2*d)/(R-d)**2
print('dg/dd at d=0:',sp.factor(sp.diff(gd,d).subs(d,0)))
# numeric scan for classification
for kv in [2,7/3,3,5,6]:
    rr=np.linspace(0.5,1,20001); gg=np.array([float(gm.subs({k:kv,R:1,G:1,rho:1,r:x})) for x in rr[::400]])
    print(kv,'monotone decreasing in r?',np.all(np.diff(gg)<=1e-12),' g(a)>g(R)?',gg[0]>gg[-1])

# 登録した答えとの照合（球を薄い円板に切って重力を足す。球殻の性質や答えの式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.integrate import quad
from scipy.optimize import brentq
def _ball(s,x):                                # 半径 s・密度 1 の球が中心から x の点につくる重力（G=1）。円板 z の重力を積分する
    f=lambda z:2*np.pi*(np.sign(x-z)-(x-z)/np.sqrt((x-z)**2+s*s-z*z))
    c=[-s,min(x,s),s]; return sum(quad(f,p,q,epsabs=1e-13,epsrel=1e-13,limit=200)[0] for p,q in zip(c,c[1:]) if q>p)
_g=lambda x,k_,R_=1.,a_=.5: _ball(R_,x)+(k_-1)*_ball(a_,x)                      # 密度1の球に、核の余分 (k−1) を重ねる
# (1) 平均密度 1、表面の層の密度 q の惑星。層の外側だけを取り除いて (外側の球殻は 0) 深さ d の重力を求める
_top=lambda d,q:(4*np.pi/3-quad(lambda x:4*np.pi*x*x*q,1-d,1)[0])/(1-d)**2
_q=[brentq(lambda q:_top(d,q)/_top(0,q)-1,.1,2) for d in (1e-3,1e-4,1e-5)]      # 掘っても g が変わらない境目。深さ→0 の極限を見る
assert _top(1e-3,.66)>_top(0,.66) and _top(1e-3,.674)<_top(0,.674)             # 境目より小さいと増え、大きいと減る
assert _top(1e-3,2/3)>_top(0,2/3)                                             # ちょうど 2/3 でも（2次の項で）増える：答え (1) の等号の扱いは報告済み
# (3) k を総当たりし、地表から核の表面まで g の増減の並びだけで分ける
_x=np.linspace(1,.5,801); _A,_B=[np.array([_ball(s,x) for x in _x]) for s in (1.,.5)]   # 地表→核
def _cls(k_):
    y=_A+(k_-1)*_B; d=np.sign(np.diff(y)[np.abs(np.diff(y))>1e-12]); n=int(np.sum(d[1:]!=d[:-1]))
    if n==0: return 'ア' if d[0]>0 else 'エ'
    assert n==1 and d[0]<0; return 'イ' if y[-1]-y[0]>1e-10 else 'ウ'                # ほかの並び（増えてから減るなど）は出ない
_ks=np.arange(1.005,12,.01); _cl=[_cls(k_) for k_ in _ks]
_edge=[(p+q,(u+v)/2) for p,q,u,v in zip(_cl,_cl[1:],_ks,_ks[1:]) if p!=q]; assert [e[0] for e in _edge]==['エウ','ウイ','イア'],_edge
assert [_cls(v) for v in (1.5,7/3,5.)]==['エ','ウ','ア'] and _cls(40.)=='ア'      # 境目の等号がどちらに入るか
# (4) g の傾きが 0 になる所
_rm=lambda R_:brentq(lambda x:_g(x+1e-4*R_,3,R_,R_/2)-_g(x-1e-4*R_,3,R_,R_/2),.6*R_,.95*R_,xtol=1e-12); _r=_rm(1.); _gm,_ga=_g(_r,3)/_g(1.,3),_g(.5,3)/_g(1.,3)
_sets=[dict(G=1.3,rho_2=.71,k=2.7,R=1.9,r=1.37),dict(G=.57,rho_2=2.3,k=6.1,R=.83,r=.49)]
check(__file__, [('2','g(r)',lambda s:s['G']*s['rho_2']*_g(s['r'],s['k'],s['R'],s['R']/2)),('4','深さ',lambda s:s['R']-_rm(s['R'])),('4','g_min/g(R)',_gm),('4','g(a)/g(R)',_ga)], vals=_sets)
_tex=[('1 ρs/ρ平均の境目',_q[-1],2/3,1e-4),('3 エとウの境目',_edge[0][1],3/2,6e-3),('3 ウとイの境目',_edge[1][1],7/3,6e-3),('3 イとアの境目',_edge[2][1],5,6e-3),
      ('4 深さ/R の近似値',1-_r,.21,.005/.21),('4 g_min/g(R) の近似値',_gm,.95,.005/.95)]
for _n,_p,_a,_e in _tex: assert abs(_p-_a)<=_e*_a,(_n,_p,_a)
print('丸める前：深さ/R =',1-_r,' g_min/g(R) =',_gm,' g(a)/g(R) =',_ga,' (1) の境目 =',_q,' (3) の境目 =',_edge)
print('PHY-GRV-017：記述の式・数値',len(_tex),'個と一致')
