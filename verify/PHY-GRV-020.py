# Q112-1: force between hemispheres of a rotating uniform asteroid
import numpy as np, sympy as sp
rng=np.random.default_rng(1)
G=M=R=1.0
def sample(n,sign):
    out=[]
    while len(out)<n:
        p=rng.uniform(-1,1,(3*n,3)); p=p[(np.linalg.norm(p,axis=1)<1)&(sign*p[:,0]>0)]
        out.extend(p.tolist())
    return np.array(out[:n])
# MC pair force (x-component on hemisphere x>0 from x<0)
est=[]
for rep in range(20):
    A=sample(3000,1); B=sample(3000,-1)
    d=A[:,None,:]-B[None,:,:]; r=np.linalg.norm(d,axis=2)
    Fx=-(G*(M/2/3000)**2*d[:,:,0]/r**3).sum()
    est.append(Fx)
print('MC attraction',-np.mean(est),'+-',np.std(est)/np.sqrt(20),' theory 3/16=',3/16)
# sympy: centroid of hemisphere and force with rotation
x,r,th,ph,w=sp.symbols('x r theta phi omega',positive=True)
Gs,Ms,Rs=sp.symbols('G M R',positive=True)
rho=Ms/(sp.Rational(4,3)*sp.pi*Rs**3)
# x = r sin th cos ph with ph in (-pi/2,pi/2)
xc=sp.integrate(r*sp.sin(th)*sp.cos(ph)*r**2*sp.sin(th),(r,0,Rs),(th,0,sp.pi),(ph,-sp.pi/2,sp.pi/2))/(sp.Rational(2,3)*sp.pi*Rs**3)
print('x_cm',sp.simplify(xc))
F=(Ms/2)*xc*(Gs*Ms/Rs**3-w**2); print('pillar force',sp.factor(F))
print('omega_c',sp.solve(F,w))
# cap check at omega_c: normal force density -(GM/R^3)x+w^2 x =0 pointwise -> any cap zero
print('pointwise',sp.simplify((-Gs*Ms/Rs**3*x+w**2*x).subs(w,sp.sqrt(Gs*Ms/Rs**3))))
# numeric example: rho=3000 kg/m^3 -> critical period
Gv=6.67e-11; rv=3000.0
Tc=2*np.pi/np.sqrt(4*np.pi*Gv*rv/3); print('critical period [h]',Tc/3600)

# 登録した答えとの照合（2つの部分の間の万有引力は，分割面の上の重力場の「張力」の積分で出し，自己力0・重心の公式を使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.integrate import quad
from scipy.optimize import brentq
assert abs(-np.mean(est)-3/16)<4*np.std(est)/np.sqrt(20)                       # 上の2体の力の和（乱数）とも合う
def _g(q,G_,M_,R_):                                                            # 中心から q の重力：内側の球殻の質量だけがきく
    return G_*quad(lambda s:4*np.pi*s*s*M_/(4/3*np.pi*R_**3),0,min(q,R_))[0]/q**2 if q>0 else 0.
def _pull(h_,G_,M_,R_):                                                        # x>h の部分が残りから引かれる力（面 x=h の全体で (g_y²+g_z²−g_x²)/8πG を足す）
    f=lambda s:(s*s-h_*h_)/(s*s+h_*h_)*_g(np.hypot(s,h_),G_,M_,R_)**2*2*np.pi*s/(8*np.pi*G_)
    e=np.sqrt(R_**2-h_**2); return quad(f,0,e,epsabs=0,epsrel=1e-10)[0]+quad(lambda t:f(1/t)/t**2,0,1/e,epsabs=0,epsrel=1e-10)[0]
def _mx(h_,M_,R_):                                                             # x>h の部分の Σx dm（円板に分けた和）
    return quad(lambda q:q*np.pi*(R_**2-q*q),h_,R_)[0]*M_/(4/3*np.pi*R_**3)
def _strut(w_,G_,M_,R_,h_=0.): return _pull(h_,G_,M_,R_)-w_**2*_mx(h_,M_,R_)   # 慣性系の運動方程式：（支柱の力）−（引力）＝−ω²Σx dm
def _wc(G_,M_,R_): return brentq(lambda w_:_strut(w_,G_,M_,R_),1e-9,9*np.sqrt(G_*M_)/R_**1.5,xtol=1e-15,rtol=1e-13)
def _T(G_,rh,R_): return 2*np.pi/_wc(G_,rh*4/3*np.pi*R_**3,R_)                 # 密度から出した周期
_Tv=_T(6.7e-11,3.0e3,1.0)
assert abs(_T(6.7e-11,3.0e3,7.3)/_Tv-1)<1e-9                                   # 半径によらない
_sets=[dict(G=1.3,M=2.1,R=.83,rho=.77,w=.61),dict(G=.57,M=3.4,R=1.7,rho=2.3,w=1.9)]   # ω<ω_c と ω>ω_c（F<0）
check(__file__, [('1','F_0',lambda s:_strut(0,s['G'],s['M'],s['R'])),('3','ω_c',lambda s:_wc(s['G'],s['M'],s['R'])),
                 ('3','周期',lambda s:_T(s['G'],s['rho'],s['R'])),('3','周期の値',float(f'{_Tv/3600:.1e}'))], vals=_sets)
_tex=[]
for _s in _sets:
    _G,_M,_R,_w=[_s[k] for k in ('G','M','R','w')]; _F=_strut(_w,_G,_M,_R); assert (_F>0)==(_w<_wc(_G,_M,_R))
    # (4) 赤道面 z=0 で分けたとき：z>0 の半球の各点の加速度 −ω²(x,y,0) の和（θ,φ の格子）。3成分とも0
    _th,_ph=np.meshgrid((np.arange(200)+.5)*np.pi/400,(np.arange(200)+.5)*np.pi/100)
    _acc=[-_w**2*(np.sin(_th)*q*np.sin(_th)).sum() for q in (np.sin(_th)*np.cos(_ph),np.sin(_th)*np.sin(_ph),0*_th)]; assert np.allclose(_acc,0,atol=1e-9)
    _tex+=[('2 F',_F,3*_M*(_G*_M-_w**2*_R**3)/(16*_R**2)),('4 F',_pull(0,_G,_M,_R)+_acc[2],3*_G*_M**2/(16*_R**2)),('3 周期 M,R',2*np.pi/_wc(_G,_M,_R),2*np.pi*np.sqrt(_R**3/(_G*_M)))]
    for _k in (.05,.3,.6,.9,.98):                                              # (5) 大小に分けても ω_c で0（ω をずらすと0でない）
        _p=_pull(_k*_R,_G,_M,_R); assert abs(_strut(_wc(_G,_M,_R),_G,_M,_R,_k*_R))<1e-6*_p and abs(_strut(_w,_G,_M,_R,_k*_R))>.05*_p
for _n,_p,_a in _tex: assert abs(_p-_a)<=1e-6*abs(_a),(_n,_p,_a)
print('PHY-GRV-020：記述の式',len(_tex),'個と一致。丸める前の周期',_Tv,'s =',_Tv/3600,'h')
