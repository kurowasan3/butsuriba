# P63-1 テーパーのある抵抗線のメートルブリッジと入れ替え法
import sympy as sp, math
from scipy.integrate import quad
rho,a,L,x,beta,Rs,Rx=sp.symbols('rho a L x beta R_s R_x',positive=True)
s=sp.symbols('s',positive=True)
r=a*(1+(beta-1)*s/L)
RAD=sp.simplify(sp.integrate(rho/(sp.pi*r**2),(s,0,x)))
RAB=sp.simplify(RAD.subs(x,L))
print('(1) R_AD=',RAD,'  R_AB=',RAB)
ratio=sp.simplify(RAD/(RAB-RAD)); print('   R_AD/R_DB=',ratio)
# (2) 数値: 1回目 Rs(AC)/Rx(CB) = ratio(x1); 入れ替え Rx/Rs = ratio(x2)
x1,x2=0.250,0.571
b2=(1-x1)*(1-x2)/(x1*x2); b=math.sqrt(b2)
Rx_=10.0*(1-x1)/(b*x1)
print('(2) beta=',b,' Rx=',Rx_, ' alt from x2:',10.0*b*x2/(1-x2))
# 真値 beta=1.5, Rx=20 から読みを再現
bt,Rxt=1.5,20.0
x1t=sp.nsolve(bt*x/(1-x)-10/Rxt,x,0.3); x2t=sp.nsolve(bt*x/(1-x)-Rxt/10,x,0.5)
print('   readings from truth',x1t,x2t)
# 数値積分で R_AD 比を確認
f=lambda s_: 1/(1+(bt-1)*s_)**2
print('   numeric ratio at x1',quad(f,0,0.25)[0]/quad(f,0.25,1)[0],' expected',bt*0.25/0.75)
# (3) 一様と仮定した場合
naive1=10*(1-x1)/x1; naive2=10*x2/(1-x2)
print('(3) naive1',naive1,' naive swap geometric mean',math.sqrt(naive1*naive2))

# 登録した答えとの照合（接点 C・D の電位を未知数にして、検流計にも抵抗のある回路を解き、電流が 0 になる条件を使う）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
import numpy as np
from scipy.optimize import brentq
_t=sp.symbols('t',positive=True); _c=(beta-1)/L                        # t=半径/a で置き換えて ρds/(πr²) を積分（ds=dt/c）
_int=lambda p,q: sp.simplify(rho/(sp.pi*a**2*_c)*sp.integrate(_t**-2,(_t,1+_c*p,1+_c*q)))
_AD,_DB,_AB=_int(0,x),_int(x,L),_int(0,L)
assert sp.simplify(_AD+_DB-_AB)==0
def _ig(r1,r2,p,q,rg=7.0,E=3.0):                                       # r1=AC, r2=CB, p=AD, q=DB。電池は A が +E、B が 0
    vc,vd=np.linalg.solve([[1/r1+1/r2+1/rg,-1/rg],[-1/rg,1/p+1/q+1/rg]],[E/r1,E/p]); return (vc-vd)/rg
_wire=lambda b,y: (quad(lambda u:(1+(b-1)*u)**-2,0,y)[0],quad(lambda u:(1+(b-1)*u)**-2,y,1)[0])   # 長さと抵抗は L、ρL/πa² を単位に
_z=lambda f: brentq(f,1e-3,1e5,xtol=1e-12,rtol=1e-13)
_x1,_x2,_R=.250,.571,10.0
_first=lambda b: _z(lambda X:_ig(_R,X,*_wire(b,_x1)))                  # 1回目のつり合いから、β を仮定したときの Rx
_g=lambda b: _ig(_first(b),_R,*_wire(b,_x2))                           # 入れ替え後の検流計の電流
_bb=np.geomspace(.05,20,60); _s=np.sign([_g(b) for b in _bb]); assert np.sum(_s[1:]!=_s[:-1])==1   # 解は1つ
_b=brentq(_g,.05,20,xtol=1e-12); _X=_first(_b)
_n1=_z(lambda X:_ig(_R,X,*_wire(1,_x1))); _n2=_z(lambda X:_ig(X,_R,*_wire(1,_x2)))                 # 一様と思い込んだときの値
_r2=lambda v: float(f'{v:.1e}')                                        # 有効数字2桁
check(__file__, [('1','R_AD',_AD),('1','R_AB',_AB),('1','R_AD/R_DB',sp.simplify(_AD/_DB)),('2','β',_r2(_b)),('2','R_x',_r2(_X)),
                 ('3','(a)',_r2(_n1)),('3','(b)',_r2(math.sqrt(_n1*_n2)))],
      vals=[{rho:1.3,a:.37,L:2.1,x:.83,beta:1.7},{rho:.6,a:1.9,L:.93,x:.71,beta:.45}])
assert abs(_n1/_X-_b)<1e-7 and abs(_n2/_X-1/_b)<1e-7                   # (3) の理由：1回目は β 倍、入れ替え後は 1/β 倍
for _bt,_Xt in ((.6,3.7),(2.3,41.)):                                   # ほかの β、Rx でも、相乗平均は真の値になる
    _y1=brentq(lambda y:_ig(_R,_Xt,*_wire(_bt,y)),.001,.999,xtol=1e-14); _y2=brentq(lambda y:_ig(_Xt,_R,*_wire(_bt,y)),.001,.999,xtol=1e-14)
    _m1=_z(lambda X:_ig(_R,X,*_wire(1,_y1))); _m2=_z(lambda X:_ig(X,_R,*_wire(1,_y2)))
    assert abs(math.sqrt(_m1*_m2)/_Xt-1)<1e-7 and abs(_m1/_Xt/_bt-1)<1e-7
print('PHY-DCC-009：丸める前',_b,_X,_n1,_n2,math.sqrt(_n1*_n2))
