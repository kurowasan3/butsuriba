# J090-1: grating with white light 400-700nm: order overlap, inverse determination of d, oblique incidence complete orders
import numpy as np, math
l1,l2=400.,700.
# overlap of order m (red end) and m+1 (violet end)
for m in range(1,5): print('m',m,' overlap',m*l2>(m+1)*l1, ' boundary eq', m*l2==(m+1)*l1)
# inverse: at sin(theta0)=0.6 only 600 and 400 present -> L=d*0.6 ; find d values (multiples) giving exactly these two wavelengths
for j in range(1,5):
    L=1200*j; ks=[k for k in range(1,100) if l1<=L/k<=l2]; print('d',L/0.6,' wavelengths',[L/k for k in ks])
# check with d=2000 that other wavelengths absent, scanning orders
d=2000.
# complete orders, normal incidence
comp=[m for m in range(-10,11) if m!=0 and abs(m*l2/d)<1]; print('normal complete',comp)
alpha=math.radians(30); s=math.sin(alpha)
comp=[m for m in range(-10,11) if m!=0 and abs(s+m*l2/d)<1 and abs(s+m*l1/d)<1]; print('oblique complete',comp,len(comp))
# partial orders at oblique
part=[m for m in range(-10,11) if m!=0 and (abs(s+m*l1/d)<1)!=(abs(s+m*l2/d)<1)]; print('partial',part)
for m in part:
    # wavelength range visible
    lo=max(l1, (-1-s)*d/m if m<0 else l1); hi=min(l2,(1-s)*d/m if m>0 else (-1-s)*d/m)
    print(' m',m,' visible up to', (1-s)*d/m if m>0 else (-1-s)*d/m)
# overlap under oblique incidence: direction sin=s+m*l/d ; overlap m & m+1 iff same as normal
print('normal partial',[m for m in range(-10,11) if m!=0 and (abs(m*l1/d)<1)!=(abs(m*l2/d)<1)])

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_sig=lambda z,k: float(f'{float(z):.{k-1}e}')                # 有効数字 k 桁（答えの桁）に丸めてから比べる
def _cmp(tab):                                               # 名前、計算、答え、値の組、（許容誤差）
    for nm,c,w,vs,*tl in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_),*tl), nm
import sympy as sp
_wl=lambda L_: [L_/k_ for k_ in range(1,200) if l1<=L_/k_<=l2]                          # d sinθ0=L_ の方向に見える波長（nm）
_Ls=[660*j for j in range(1,60) if len(_wl(660*j))==2 and np.allclose(_wl(660*j),[660,440])]; assert len(_Ls)==1
_d=_Ls[0]/.66                                                # nm
def _seen(m_,sa,d_): return [abs(sa+m_*l_/d_)<1 for l_ in np.linspace(l1,l2,61)]          # sinθ=sinα+mλ/d
_full=lambda sa,d_: [m_ for m_ in range(-30,31) if m_ and all(_seen(m_,sa,d_))]
_ob,_no=_full(.5,_d),_full(0,_d)
check(__file__, [('2','d',_d/1000), ('2','660 nm の光の次数',_Ls[0]/660), ('2','440 nm の光の次数',_Ls[0]/440), ('4','完全なスペクトルの個数',len(_ob)), ('4','次数',_ob)])
def _path(al,th,d_=2.,R_=1e6):                               # 遠くの光源→スリット(0,0),(0,d)→遠くの観測点 の道のりの差
    S_,P_=-R_*np.array([np.cos(al),np.sin(al)]),R_*np.array([np.cos(th),np.sin(th)]); g_=lambda q: np.linalg.norm(q-S_)+np.linalg.norm(P_-q)
    return g_(np.zeros(2))-g_(np.array([0,d_]))
_m=sp.symbols('m')
_tex=[('1 境界',sp.solve(700*_m-400*(_m+1),_m)[0],sp.Rational(4,3),[{}])]+[(f'3 経路差 {_j}',_path(_a,_t),2*(np.sin(_t)-np.sin(_a)),[{}],1e-4) for _j,(_a,_t) in enumerate(((.5,.9),(.3,-.7)))]
_tex+=[('5 上限',_sig(2*_d/l2,2),5.7,[{}])]
_cmp(_tex)
assert sorted(_no)==[-2,-1,1,2] and len(_ob)==len(_no)+1
_ov=lambda m_,sa,d_: max(sa+m_*l1/d_,sa+m_*l2/d_)>min(sa+(m_+1)*l1/d_,sa+(m_+1)*l2/d_)      # m 次の赤の端が m+1 次の紫の端をこえる
assert all(_ov(m_,sa,d_)==(m_>=2) for m_ in range(1,9) for sa in (0,.2,.5,.9) for d_ in (900.,2000.,7300.))      # d にも α にもよらず 2次と3次から
_most=0
for _a in np.linspace(0,np.pi/2,3001)[:-1]:                  # (5) α を総当たり
    _s=np.sin(_a); _F=[m_ for m_ in range(-7,8) if m_ and abs(_s+m_*l1/_d)<1 and abs(_s+m_*l2/_d)<1]; _p,_q=sum(z>0 for z in _F),sum(z<0 for z in _F)
    assert _p<(1-_s)*_d/l2 or _p==0; assert _q<(1+_s)*_d/l2; _most=max(_most,_p+_q)
assert _most==5
