# P38-1 主虹・副虹の角度，停留条件，色の順，存在条件
import numpy as np, sympy as sp
from scipy.optimize import minimize_scalar
a,n=sp.symbols('alpha n',positive=True)
b=sp.asin(sp.sin(a)/n)
Th1=4*b-2*a                 # 対日点方向からの角（主虹）
Th2=sp.pi+2*a-6*b           # 副虹
for k,Th in [(1,Th1),(2,Th2)]:
    d=sp.diff(Th,a)
    # 停留条件の確認：cos^2 a = (n^2-1)/(k(k+2))
    c2=(n**2-1)/(k*(k+2))
    a0=sp.acos(sp.sqrt(c2))
    for nv in [sp.Rational(4,3), sp.Rational(3,2)]:
        print(k, nv, sp.N(d.subs(a,a0).subs(n,nv)))
# 直接の光線追跡（ベクトル）で偏角を計算し，式と照合
def trace(bimp,nn,k):
    # 単位円，光は +x 向き，衝突径数 bimp (y座標 = -bimp で下から，符号は無関係)
    p=np.array([-np.sqrt(1-bimp**2),bimp]); d=np.array([1.,0.])
    def refract(d,nrm,n1,n2):
        cosi=-np.dot(nrm,d); r=n1/n2; k2=1-r*r*(1-cosi**2)
        return r*d+(r*cosi-np.sqrt(k2))*nrm
    nrm=p/np.linalg.norm(p); d=refract(d,nrm,1,nn)
    for i in range(k+1):
        # 球内を進む
        t=-2*np.dot(p,d); p=p+t*d
        nrm=p
        if i<k: d=d-2*np.dot(d,nrm)*nrm
    d=refract(d,-nrm,nn,1) if False else None
    # 出射
    nrm_out=p; cosi=np.dot(nrm_out,dprev) if False else None
    return p
def deviation(bimp,nn,k):
    p=np.array([-np.sqrt(1-bimp**2),bimp]); d=np.array([1.,0.])
    def refr(d,nrm,r):
        cosi=-np.dot(nrm,d); k2=1-r*r*(1-cosi**2)
        return r*d+(r*cosi-np.sqrt(k2))*nrm
    d=refr(d,p,1/nn)
    for i in range(k+1):
        t=-2*np.dot(p,d); p=p+t*d
        if i<k: d=d-2*np.dot(d,p)*p
    d=refr(d,-p,nn)
    # 対日点方向（-x）とのなす角
    return np.degrees(np.arccos(np.clip(-d[0],-1,1)))
def formula(bimp,nn,k):
    al=np.arcsin(bimp); be=np.arcsin(bimp/nn)
    return np.degrees(4*be-2*al) if k==1 else np.degrees(abs(np.pi+2*al-6*be))
for bb in [0.3,0.7,0.9]:
    print('trace vs formula', deviation(bb,4/3,1),formula(bb,4/3,1), deviation(bb,4/3,2),formula(bb,4/3,2))
for nn in [4/3,1.331,1.343,1.5]:
    r1=minimize_scalar(lambda x:-deviation(x,nn,1),bounds=(0,0.9999),method='bounded')
    r2=minimize_scalar(lambda x:deviation(x,nn,2),bounds=(0,0.9999),method='bounded')
    c1=np.sqrt((nn*nn-1)/3); c2=np.sqrt((nn*nn-1)/8)
    print(nn,'primary max %.3f'%(-r1.fun),'formula %.3f'%formula(np.sin(np.arccos(c1)),nn,1),
          ' secondary min %.3f'%r2.fun,'formula %.3f'%formula(np.sin(np.arccos(c2)),nn,2))
print('alpha,beta n=4/3 k=2', np.degrees(np.arccos(np.sqrt((16/9-1)/8))), np.degrees(np.arcsin(np.sin(np.arccos(np.sqrt((16/9-1)/8)))*3/4)))
print('alpha,beta n=4/3 k=1', np.degrees(np.arccos(np.sqrt((16/9-1)/3))), np.degrees(np.arcsin(np.sin(np.arccos(np.sqrt((16/9-1)/3)))*3/4)))
# n=2.2 で主虹（極大）がないこと：Th1 は単調増加
bs=np.linspace(0.001,0.999,2000); v=[formula(x,2.2,1) for x in bs]
print('n=2.2 monotonic:',np.all(np.diff(v)>0))
v=[formula(x,2.5,2) for x in bs]; print('n=2.5 secondary has interior min:', np.argmin(v) not in (0,len(v)-1))
v=[formula(x,3.2,2) for x in bs]; print('n=3.2 secondary min at end?:', np.argmin(v), len(v))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_r2=lambda z: float(f'{float(z):.2g}')
def _ext(nn,k):                                                # 光線追跡で極値を探す：(角, α)
    r_=minimize_scalar(lambda q: (-1 if k==1 else 1)*deviation(np.sin(q),nn,k),bounds=(.01,np.pi/2-.001),method='bounded',options={'xatol':1e-10})
    return abs(r_.fun),r_.x
_E1,_E2=_ext(4/3,1),_ext(4/3,2); _hn=1e-3
_g1,_g2=[(_ext(4/3+_hn,k)[0]-_ext(4/3-_hn,k)[0])/(2*_hn) for k in (1,2)]        # 極値の角の n による変化率（度）
_wid=abs(_g1)*(1.343-1.331)
check(__file__, [('3','主虹',_r2(_E1[0])), ('3','副虹',_r2(_E2[0])), ('4',1,_r2(_wid))])
# (1) 向きの変化を足し上げた角と光線追跡
for _nn in (1.331,4/3,1.5):
    for _al in np.linspace(.05,1.5,30):
        _b=np.arcsin(np.sin(_al)/_nn)
        for _k in (1,2):
            _D=2*(_al-_b)+_k*(np.pi-2*_b); _want=np.pi-_D if _k==1 else _D-np.pi
            _fm=4*_b-2*_al if _k==1 else np.pi+2*_al-6*_b
            assert abs(_want-_fm)<1e-12 and abs(np.degrees(abs(_fm))-deviation(np.sin(_al),_nn,_k))<1e-5
# (2) 光線追跡の極値の α と、そこでの dβ/dα
    for _k in (1,2):
        _x=_ext(_nn,_k)[1]; assert abs(np.cos(_x)**2-(_nn**2-1)/(_k*(_k+2)))<1e-5
        assert abs(np.cos(_x)/(_nn*np.sqrt(1-(np.sin(_x)/_nn)**2))-1/(_k+1))<1e-5
# (3) b を 0〜r で走査：主虹と副虹の間にはどちらの光も来ない
_bs=np.linspace(0,.99999,4001); _t1=np.array([deviation(q,4/3,1) for q in _bs]); _t2=np.array([deviation(q,4/3,2) for q in _bs])
assert _t1.max()<=_E1[0]+1e-6 and _t2.min()>=_E2[0]-1e-6 and _E1[0]<_E2[0]
# (4) 増減、色の並び（1.331 が赤、1.343 が紫）、幅
_R1,_V1,_R2,_V2=_ext(1.331,1)[0],_ext(1.343,1)[0],_ext(1.331,2)[0],_ext(1.343,2)[0]
assert _g1<0<_g2 and _R1>_V1 and _V2>_R2 and abs(_R1-_V1-_wid)<.02
# (5) n を走査して、0<α<90° に極値がある範囲を探す
_aa=np.linspace(0,np.pi/2,200001)[1:-1]
def _has(nn,k):
    b_=np.arcsin(np.sin(_aa)/nn); y_=4*b_-2*_aa if k==1 else np.pi+2*_aa-6*b_; g_=np.diff(y_); return bool(np.any(g_[1:]*g_[:-1]<0))
for _k,_nm in ((1,2),(2,3)):
    for _nn in np.arange(1.015,4,.03): assert _has(_nn,_k)==(_nn<_nm), (_k,_nn)
    assert _has(_nm-.001,_k) and not _has(_nm+.001,_k)
print('主虹, 副虹, 幅 =',_E1[0],_E2[0],_wid,' 直接の差',_R1-_V1)
