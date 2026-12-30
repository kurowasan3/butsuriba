# Q111-1: solid hemisphere: field at center of flat face and at the pole
import numpy as np, sympy as sp
from scipy.integrate import tplquad
G=rho=R=1.0
g0=4*np.pi/3
# field z-component at point (0,0,z0) from hemisphere z>=0, r<=R (spherical coords)
def gz(z0):
    f=lambda r,th,ph: r**2*np.sin(th)*(r*np.cos(th)-z0)/((r*np.sin(th))**2+(r*np.cos(th)-z0)**2)**1.5
    val,err=tplquad(f,0,2*np.pi,0,np.pi/2,0,R,epsabs=1e-9,epsrel=1e-9)
    return val
gO=gz(0.0); print('g at O',gO,' theory pi =',np.pi,' ratio',gO/g0)
gP=-gz(1.0-1e-9); print('g at pole',gP,' theory',2/3*(3-np.sqrt(2))*np.pi,' ratio',gP/g0,(3-np.sqrt(2))/2)
# sympy: shell result and disk-sum result
th,s=sp.symbols('theta s',positive=True); Gs,sig,Rs=sp.symbols('G sigma R',positive=True)
shell=sp.integrate(Gs*sig*2*sp.pi*Rs**2*sp.sin(th)*sp.cos(th)/Rs**2,(th,0,sp.pi/2)); print('hemishell',shell)
disk=sp.integrate(2*sp.pi*Gs*(1-sp.sqrt(s/(2*Rs))),(s,0,Rs)); print('pole via disks',sp.simplify(disk))
z=sp.symbols('z',positive=True)
other=sp.integrate(2*sp.pi*Gs*(1-(Rs+z)/sp.sqrt(2*Rs*(Rs+z))),(z,0,Rs)); print('other hemisphere at P',sp.simplify(other))
print('superposition',sp.simplify(sp.Rational(4,3)*sp.pi*Gs*Rs-other - disk))

# 登録した答えとの照合（2通りの数値積分：円板→細い輪に分けた和と、点から見た各方向の物質の長さの和。球との重ね合わせは使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.integrate import quad
def _ring(s,rad2,z):                           # 円板（高さ s、半径² rad2）を輪に分ける。輪を見る角 t で書くと 輪の重力の軸成分 = 2πGρ sin t dt
    return quad(lambda t:2*np.pi*np.sin(t),0,np.arctan2(np.sqrt(max(rad2,0)),abs(s-z)),epsabs=1e-13)[0]*np.sign(s-z)
def _disks(z,R_=1.): return quad(lambda s:_ring(s,R_*R_-s*s,z),0,R_,epsabs=1e-11,epsrel=1e-11,limit=200)[0]     # 軸上の点 z での重力（上向き正、G=ρ=1）
def _rays(z,R_=1.):                            # 1/r² と体積 r²dr が打ち消すので、方向ごとの「半球の中を通る長さ」を足す
    def seg(t):
        c=np.cos(t); D=(z*c)**2-(z*z-R_*R_)
        if D<=0 or abs(c)<1e-15: return 0.
        lo,hi=max(-z*c-np.sqrt(D),0),-z*c+np.sqrt(D); p=-z/c                       # 球の中にある区間と、平面 z=0 を横切る所
        lo,hi=(max(lo,p),hi) if c>0 else (lo,min(hi,p)); return max(hi-lo,0)
    cut=[0,np.pi/4,np.pi/2,3*np.pi/4,np.pi]
    return sum(quad(lambda t:2*np.pi*np.sin(t)*np.cos(t)*seg(t),p,q,epsabs=1e-12,epsrel=1e-12)[0] for p,q in zip(cut,cut[1:]))
_z=dict(O=0.,P=1.,Q=-1.); _f={k:(_disks(v),_rays(v)) for k,v in _z.items()}
for _k,(_a,_b) in _f.items(): assert abs(_a-_b)<1e-8,(_k,_a,_b)                  # 2通りが合う
assert _f['O'][0]>0 and _f['Q'][0]>0 and _f['P'][0]<0                             # O・Q では頂点の向き、P では O の向き
_full=lambda z:_rays(z)-_rays(-z)                                                # 半球2つ（もとの球）。下の半球は上下を逆にしたもの
_g0=-_full(1.); assert abs(_g0-4*np.pi/3)<1e-8                                    # もとの球の表面の重力（質量が中心にあるときと同じ）
_scale=lambda k:(lambda s:abs(_disks(_z[k]*s['R'],s['R']))*s['G']*s['rho'])
def _shell(s,r_=1.7):                          # (1) 半球殻を輪に分ける。半径 r によらないことも見る
    v=[quad(lambda t:s['G']*s['sigma']*2*np.pi*(x*np.sin(t))*x*np.cos(t)/x**2,0,np.pi/2)[0] for x in (r_,.3)]; assert abs(v[0]-v[1])<1e-12; return v[0]
_sets=[dict(G=1.3,rho=.71,R=1.9,sigma=.43),dict(G=.57,rho=2.3,R=.83,sigma=1.7)]
_rO,_rP=[abs(_f[k][0])/_g0 for k in 'OP']; assert _rP>_rO                         # P の方が大きい
check(__file__, [('1','重力の大きさ',_shell),('2','g_O',_scale('O')),('2','g_O/g_0',_rO),('3','g_Q',_scale('Q')),('4','g_P',_scale('P')),('4','g_P/g_0',_rP)], vals=_sets)
_tex=[('4 g_P/g_0 の近似値',_rP,.79,2)]
for _n,_p,_a,_k in _tex: assert round(_p,_k)==_a,(_n,_p,_a)
print('丸める前：g_O, g_P, g_Q（GρR）=',*[abs(_f[k][0]) for k in 'OPQ'],' g_O/g0, g_P/g0 =',_rO,_rP)
print('PHY-GRV-019：記述の数値',len(_tex),'個と一致')
