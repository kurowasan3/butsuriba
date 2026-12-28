# S0411-1 Young double slit with polarizers on each slit, elliptically polarized light
import numpy as np, sympy as sp
def pattern(a,b,theta,phis):
    t=np.linspace(0,2*np.pi,4000,endpoint=False)  # psi = omega t
    out=[]
    eth=np.array([np.cos(theta),np.sin(theta)])
    for phi in phis:
        # slit1 polarizer along x ; slit2 along e_theta, its light delayed by phase phi
        E1x=a*np.cos(t); E1=np.array([E1x,0*t])
        psi2=t-phi
        Eth=a*np.cos(theta)*np.cos(psi2)+b*np.sin(theta)*np.sin(psi2)
        E2=np.outer(eth,Eth)
        E=E1+E2
        out.append(np.mean(E[0]**2+E[1]**2)*2)  # x2: amplitude^2 normalization
    return np.array(out)
phis=np.linspace(-np.pi,np.pi,3601)
def analyse(a,b,theta):
    I=pattern(a,b,theta,phis); k=np.argmax(I)
    V=(I.max()-I.min())/(I.max()+I.min())
    return phis[k],V
# circular light
for th in [np.pi/6,np.pi/4,np.pi/3]:
    phimax,V=analyse(1,1,th)
    print('circular theta=%.3f: bright at phi=%.4f (theory %.4f), V=%.4f (theory %.4f)'%(th,phimax,-th,V,np.cos(th)))
# elliptic b=sqrt3 a, theta=45
phimax,V=analyse(1,np.sqrt(3),np.pi/4)
print('b/a=sqrt3, theta=45: phi_bright=%.4f (theory -pi/3=%.4f), V=%.4f (theory 2/3)'%(phimax,-np.pi/3,V))
# without polarizer on slit2 check intensity sums with a,b (original-type): skip
# symbolic formula
a,b,th,phi,psi=sp.symbols('a b theta phi psi',real=True)
E2=a*sp.cos(th)*sp.cos(psi-phi)+b*sp.sin(th)*sp.sin(psi-phi)
Ex=a*sp.cos(psi)+E2*sp.cos(th); Ey=E2*sp.sin(th)
I=sp.integrate(sp.expand(Ex**2+Ey**2),(psi,0,2*sp.pi))/sp.pi
I=sp.simplify(sp.expand_trig(I))
A2=a**2*sp.cos(th)**2+b**2*sp.sin(th)**2
beta=sp.atan(b/a*sp.tan(th))
test=a**2+A2+2*a*sp.sqrt(A2)*sp.cos(th)*sp.cos(phi+beta)
import random
for _ in range(5):
    vals={a:random.uniform(0.5,2),b:random.uniform(0.5,2),th:random.uniform(-1.4,1.4),phi:random.uniform(-3,3)}
    print('symbolic check',float(I.subs(vals)),float(test.subs(vals)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
# 複素振幅：cosψ→1、sinψ→-i。S2 の光は、透過軸方向の成分 a cosθ+b sinθ(-i)=A e^{-iβ}
_e=lambda a_,b_,t_: np.array([a_,b_*-1j])@np.array([np.cos(t_),np.sin(t_)])
_dl=lambda s_,u_: 2*np.pi/s_['lam']*2*s_['s']*u_/(np.hypot(s_['L'],u_-s_['s']/2)+np.hypot(s_['L'],u_+s_['s']/2))      # 経路差 S2P-S1P（厳密）の位相
_gr=np.arange(64)*2*np.pi/64
def _fr(a_,b_,t_):                                        # 位相差を1周期動かした強さから、平均 C0、振幅 C1、明線の位相差
    E_=np.array([a_,0])[:,None]+np.outer([np.cos(t_),np.sin(t_)],_e(a_,b_,t_)*np.exp(-1j*_gr))
    I_=(abs(E_)**2).sum(0); c_=(I_*np.exp(-1j*_gr)).mean(); return I_.mean(),2*abs(c_),-np.angle(c_)
def _track(b_,t_): return np.unwrap([_fr(1,b_,q_)[2] for q_ in np.linspace(0,t_,400)])[-1]      # θ=0 で O にあった明線を連続的に追う
_V=lambda a_,b_,t_: _fr(a_,b_,t_)[1]/_fr(a_,b_,t_)[0]
_bs=[q_ for q_ in np.linspace(-30,30,1202)]; _sh=[_track(q_,np.pi/4)/(2*np.pi) for q_ in _bs]      # b/a を走査：縞の間隔を単位とした移動
def _sol(v_): return [brentq(lambda q_:_track(q_,np.pi/4)/(2*np.pi)-v_,p_,q_) for p_,q_,k_,l_ in zip(_bs,_bs[1:],_sh,_sh[1:]) if (k_-v_)*(l_-v_)<0]
_r4,_r5=_sol(-1/6),_sol(1/6); assert len(_r4)==1 and len(_r5)==1      # S2 の側（u<0）、S1 の側（u>0）。解は1つずつ
def _set(a_,b_,t_,**k_): return {'a':a_,'b':b_,'theta':t_,'A':abs(_e(a_,b_,t_)),**k_}
_v41=[_set(1.3,.7,.52,s=2.3e-4,L=1.37,lam=5.3e-7,u=1.9e-4), _set(.6,1.9,1.07,s=1.7e-4,L=.89,lam=6.1e-7,u=-3.1e-4)]
check(__file__, [('1','A',lambda s_:abs(_e(s_['a'],s_['b'],s_['theta']))), ('1','tan(β)',lambda s_:np.tan(-np.angle(_e(s_['a'],s_['b'],s_['theta'])))),
      ('2','Δ(u)',lambda s_:_dl(s_,s_['u'])), ('2','C_0',lambda s_:_fr(s_['a'],s_['b'],s_['theta'])[0]), ('2','C_1',lambda s_:_fr(s_['a'],s_['b'],s_['theta'])[1]),
      ('3','u_0',lambda s_:brentq(lambda u_:_dl(s_,u_)-_track(1,s_['theta']),-.01,.01,xtol=1e-15)), ('3','V',lambda s_:_V(s_['a'],s_['a'],s_['theta'])),
      ('4','b/a',_r4[0]), ('4','V',_V(1,_r4[0],np.pi/4))], vals=_v41, tol=3e-6)
for _s in _v41:                                           # 明線の位相差は -β、強さは kの式の形
    _a,_b,_t=_s['a'],_s['b'],_s['theta']; assert abs(_fr(_a,_b,_t)[2]-np.angle(_e(_a,_b,_t)))<1e-9
assert abs(_r5[0]+np.sqrt(3))<1e-9                         # S1 の側なら b=-√3 a（電場の回る向き E×dE/dψ=ab の符号が逆）
_rot=lambda b_: np.cos(.3)*b_*np.cos(.3)-b_*np.sin(.3)*(-np.sin(.3)); assert _rot(_r4[0])>0>_rot(_r5[0])
for _b,_t in [(1,np.pi/6),(1,np.pi/3),(np.sqrt(3),np.pi/4)]:      # 時間平均を直接とった数値計算とも比べる
    _p,_c=analyse(1,_b,_t); assert abs(_p-_fr(1,_b,_t)[2])<2e-3 and abs(_c-_V(1,_b,_t))<1e-5
