# N08-1: Michelson with two wavelengths -> visibility beats
import sympy as sp, numpy as np
x,l1,l2=sp.symbols('x lambda1 lambda2',positive=True)
I=(1+sp.cos(4*sp.pi*x/l1))+(1+sp.cos(4*sp.pi*x/l2))
I2=2*(1+sp.cos(2*sp.pi*x*(1/l1+1/l2))*sp.cos(2*sp.pi*x*(1/l1-1/l2)))
print("identity:",sp.simplify(sp.expand_trig(sp.expand(I-I2))) , [float((I-I2).subs({x:v,l1:0.589,l2:0.5896})) for v in [0.1,7.3,123.4]])
L=289.4e3; N=982  # nm
lam1=4*L/(2*N+1); lam2=4*L/(2*N-1); print("lam1,lam2,dlam:",lam1,lam2,lam2-lam1, "Delta x check", lam1*lam2/(2*(lam2-lam1)))
print("first vanishing for Na 589.0/589.6 (mm):",589.0*589.6/(4*0.6)*1e-6)
# numeric: count maxima between successive vanishing points
xs=np.linspace(0,0.7e6,14000001)  # nm
Iv=np.cos(4*np.pi*xs/lam1)+np.cos(4*np.pi*xs/lam2)
env=np.abs(np.cos(2*np.pi*xs*(1/lam1-1/lam2)))
z=xs[1:-1][(env[1:-1]<env[:-2])&(env[1:-1]<env[2:])]; print("vanishing x(nm):",z[:3])
seg=(xs>z[0])&(xs<z[1]); s=Iv[seg]; pk=np.sum((s[1:-1]>s[:-2])&(s[1:-1]>s[2:])); print("maxima between:",pk)
# unequal intensities 9:1 near envelope minimum
I1,I2_=9,1
xx=np.linspace(z[0]-2000,z[0]+2000,400001)
Iu=I1*(1+np.cos(4*np.pi*xx/lam1))+I2_*(1+np.cos(4*np.pi*xx/lam2))
print("max/min near vanishing:",Iu.max()/Iu.min())

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_X,_l=sp.symbols('X lambda',positive=True)
_dph=lambda y,w_: 2*sp.pi*2*y/w_                               # 鏡を y 動かすと経路は 2y 変わる
_cnt=sp.simplify(_dph(_X,_l)/(2*sp.pi))                        # 位相 2π ごとに極大1回
_rel=sp.simplify(_dph(x,l1)-_dph(x,l2))                        # 2つの波長の縞のずれ
_xv=sp.solve(sp.Eq(_rel,sp.pi),x)[0]; _xn=sp.solve(sp.Eq(_rel,3*sp.pi),x)[0]        # 消える位置と、その次
_q1,_q2=sp.symbols('q1 q2',positive=True)                      # 1/λ1, 1/λ2（nm^-1）
_so=sp.solve([sp.Eq((_xn-_xv).subs({l1:1/_q1,l2:1/_q2}),L), sp.Eq((_dph(L,1/_q1)+_dph(L,1/_q2))/2,2*sp.pi*N)],[_q1,_q2],dict=True); assert len(_so)==1
_L1,_L2=float(1/_so[0][_q1]),float(1/_so[0][_q2]); _r4=lambda z: float(f'{z:.4g}')      # 有効数字4桁
_ph=sp.symbols('phi',real=True)
_I9=9*(1+sp.cos(_ph))+1*(1+sp.cos(_ph+sp.pi)); _pp=sp.Interval(0,2*sp.pi)
_ra=sp.maximum(_I9,_ph,_pp)/sp.minimum(_I9,_ph,_pp)
check(__file__, [('1',1,_cnt), ('2','x',_xv), ('3','λ_1',_r4(_L1)), ('3','λ_2',_r4(_L2)), ('4',1,_ra)],
      vals=[{_X:7.3,_l:.61,l1:.53,l2:.59},{_X:41.,_l:.47,l1:.61,l2:.6137}])
_g=np.linspace(0,40*.61/2+.1,400001)[1:]; _s=np.cos(4*np.pi*_g/.61); assert np.sum((_s[1:-1]>_s[:-2])&(_s[1:-1]>_s[2:]))==40    # X=20λ で極大 40 回
_z0=float(_xv.subs({l1:_L1,l2:_L2})); assert abs(z[0]/_z0-1)<1e-5 and abs((z[1]-z[0])/L-1)<1e-5       # はじめて消える位置、次までの距離
assert abs(int(pk)-N)<=1 and abs(Iu.max()/Iu.min()-9)<.01      # 端の数え方で ±1
print('λ1, λ2 =',_L1,_L2,' 極大の数',pk)
