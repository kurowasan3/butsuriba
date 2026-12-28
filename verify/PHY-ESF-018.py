# Q114-1 verification: charged pendulum pushed aside by charge approaching along vertical
import numpy as np, sympy as sp
from scipy.optimize import minimize_scalar, brentq
# (2) critical distance via sympy second derivative of potential
phi,s,K,l,mg=sp.symbols('phi s K l mg',positive=True)
d=sp.sqrt(l**2+(l+s)**2-2*l*(l+s)*sp.cos(phi))
U=-mg*l*sp.cos(phi)+mg*K/d          # K = kQq/(mg)
U2=sp.simplify(sp.diff(U,phi,2).subs(phi,0))
print('U2(0)=',sp.factor(U2))        # >0 stable
U4=sp.simplify(sp.diff(U,phi,4).subs(phi,0))
print('U4 at bifurcation:',sp.factor(sp.simplify(U4.subs(K,s**3/(l+s)))))  # >0 => continuous (supercritical)
# numeric: l=1, mg=1, K=0.02 ; track equilibrium as s decreases
lv,Kv=1.0,0.02
def Uf(p,sv):
    dd=np.sqrt(lv**2+(lv+sv)**2-2*lv*(lv+sv)*np.cos(p))
    return -np.cos(p)+Kv/dd
s0=brentq(lambda x:x**3-Kv*(lv+x),1e-6,5)
print('s0 =',s0)
p=1e-3; prev=None; maxjump=0
for sv in np.linspace(1.0,0.0,20001):
    # local minimization from previous phi (quasi-static following)
    res=minimize_scalar(lambda q:Uf(q,sv),bounds=(max(p-0.05,1e-9),min(p+0.05,3.0)),method='bounded')
    pn=res.x
    if prev is not None: maxjump=max(maxjump,abs(pn-p))
    p=pn; prev=pn
    # tension check
print('max step jump in phi:',maxjump)
r=2*lv*np.sin(p/2); h=lv*(1-np.cos(p))
print('final r',r,'theory',(Kv*lv)**(1/3))
print('final h',h,'theory',(Kv*lv)**(2/3)/(2*lv))
W=h*1+Kv/r   # mg h + kQq/r  (initial U: -mgl, Coulomb 0)
print('W/(mgh)=',W/h)
# tension at final state positive?
th=p; F=Kv/r**2
# radial balance: T = mg cos th + F * component along string toward O
ball=np.array([lv*np.sin(th),-lv*np.cos(th)]); src=np.array([0,-lv])
u=(ball-src)/np.linalg.norm(ball-src); towardO=-ball/lv
T=1*np.cos(th) - F*np.dot(u,towardO)
print('tension final (mg units):',T)

# (3) triangle OCA exists only if r=(kQql/mg)^(1/3) < 2l, i.e. kQq < 8 m g l^2
print('r = 2l at kQq/(mg l^2) =', sp.solve(sp.Eq((K*l)**sp.Rational(1,3),2*l),K))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.integrate import quad, solve_ivp
def _force(v,ph,sv):                    # A にはたらく重力＋クーロン力の（接線成分, 糸に沿って外向きの成分）とクーロン力。O が原点
    A=np.array([v['l']*np.sin(ph),-v['l']*np.cos(ph)]); D=A-np.array([0,-(v['l']+sv)])
    Fc=v['k']*v['Q']*v['q']*D/np.hypot(*D)**3; F=Fc+np.array([0,-v['m']*v['g']])
    return F@np.array([np.cos(ph),np.sin(ph)]),F@np.array([np.sin(ph),-np.cos(ph)]),Fc
def _eq(v,sv):                          # 横にそれたつり合いの角：接線成分/sinφ の符号の変わり目を走査で全部さがす
    f=lambda p:_force(v,p,sv)[0]/np.sin(p); G=np.linspace(1e-4,np.pi-1e-4,400); y=[f(p) for p in G]
    z=[brentq(f,G[i],G[i+1],xtol=1e-14) for i in range(399) if y[i]*y[i+1]<0]
    assert len(z)<=1 and (not z or y[0]>0)                           # 1つだけで，安定（押し出す力から戻す力へ変わる）
    return z[0] if z else None
def _coef(v,sv): return (_force(v,1e-5,sv)[0]-_force(v,-1e-5,sv)[0])/2e-5
def _s0(v): return brentq(lambda x:_coef(v,x),1e-2*v['l'],1e2*v['l'],xtol=1e-13)
def _fast(v,sv):                        # 上と同じつり合いの角（走査なし）
    f=lambda p:_force(v,p,sv)[0]/np.sin(p); return brentq(f,1e-5,np.pi-1e-5,xtol=1e-14) if f(1e-5)>0 else 0.
def _work(v):                           # 手の力（B が受けるクーロン力の鉛直成分とつり合う力）を B の道のりで積分
    s0v=_s0(v); C=v['k']*v['Q']*v['q']
    f=lambda sv:_force(v,_fast(v,sv),sv)[2][1]
    return quad(lambda u:C,0,1/s0v)[0]+quad(f,0,s0v,epsrel=1e-9,limit=100)[0]                     # 前半は u=1/s で，A は C のまま
_raw=[dict(m=1.3,g=9.8,l=.71,k=2.1,Q=.9,q=1.4,s=1.6),dict(m=.42,g=3.7,l=1.9,k=1.2,Q=3.1,q=2.3,s=4.4)]
_vals=[{**v,'h':v['l']*(1-np.cos(_eq(v,0.)))} for v in _raw]
assert all(v['k']*v['Q']*v['q']<8*v['m']*v['g']*v['l']**2 for v in _vals)
_r=lambda v:2*v['l']*np.sin(_eq(v,0.)/2)
check(__file__, [('1','T',lambda v:_force(v,0.,v['s'])[1]), ('3','r',_r), ('3','糸の張力',lambda v:_force(v,_eq(v,0.),0.)[1]), ('4','W',_work)], vals=_vals)
_tex=[('2 接線成分',lambda v:_coef(v,v['s']),lambda v:v['k']*v['Q']*v['q']*(v['l']+v['s'])/v['s']**3-v['m']*v['g']),      # 記述欄の式（名前、計算、答え）
      ('2 s0',lambda v:_s0(v)**3,lambda v:v['k']*v['Q']*v['q']/(v['m']*v['g'])*(v['l']+_s0(v))),
      ('2 T(s0)',lambda v:_force(v,0.,_s0(v))[1],lambda v:v['m']*v['g']*v['l']/(v['l']+_s0(v))),
      ('3 h r',lambda v:v['h'],lambda v:_r(v)**2/(2*v['l'])),
      ('3 h',lambda v:v['h'],lambda v:(v['k']*v['Q']*v['q']*v['l']/(v['m']*v['g']))**(2/3)/(2*v['l']))]
for _n,_c,_f in _tex:
    for _v in _vals: assert abs(_c(_v)/_f(_v)-1)<1e-6, _n
# kQq/(mgl^2) を 0 から 8 まで走査：C にとどまれるのは s>s0 だけ，その先は横のつり合いが1つだけつづき，糸はたるまない
for _K in (.02,.5,2.,3.9,4.1,6.,7.9):
    _v=dict(m=1.,g=1.,l=1.,k=1.,Q=1.,q=_K); _s=_s0(_v)
    assert [_coef(_v,x*_s)>0 for x in (.3,.9,.999,1.001,1.1,3.)]==[True]*3+[False]*3
    assert _eq(_v,1.001*_s) is None
    for x in (0.,.2,.5,.8,.97): _p=_eq(_v,x*_s); assert _p and _force(_v,_p,x*_s)[1]>0
assert _eq(dict(m=1.,g=1.,l=1.,k=1.,Q=1.,q=8.01),0.) is None           # 8mgl^2 を超えると O の真上へ
# 運動方程式：s0 のすぐ外では小さく揺れるだけ，すぐ内では離れていく
_v=_raw[0]; _s=_s0(_v)
for _x,_out in ((1.05,False),(.95,True)):
    _o=solve_ivp(lambda t,y:[y[1],_force(_v,y[0],_x*_s)[0]/(_v['m']*_v['l'])],[0,12],[1e-3,0],rtol=1e-9,atol=1e-12)
    assert (abs(_o.y[0]).max()>.1)==_out and (_out or abs(_o.y[0]).max()<1.01e-3)
assert abs(r/(Kv*lv)**(1/3)-1)<1e-6 and abs(W/h-3)<1e-5 and abs(T-1)<1e-6 and maxjump<.01      # ゆっくり追ったつり合い（元の計算）
