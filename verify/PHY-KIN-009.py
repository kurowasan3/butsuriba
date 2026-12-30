# J003-1 検証：粗い斜面を上って戻る物体の通過時刻から加速度・初速・傾き・摩擦係数を求める逆問題
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
d,t1,t2,t3=sp.Rational(3,4),sp.Rational(1,4),sp.Integer(1),sp.Rational(3,2)
k=t1/(t3-t2); print('k=sqrt(a_d/a_u)=',k)
tau3=t3/(1+k); tau2=t2-k*tau3; print('tau3,tau2',tau3,tau2)
ad=2*d/(tau3**2-tau2**2); au=ad/k**2; print('a_d, a_u =',ad,au)
v0=au*k*tau3; print('v0 =',v0)
g=sp.Rational(98,10)
s=(au+ad)/(2*g); muc=(au-ad)/(2*g); c=sp.sqrt(1-s**2); mu=muc/c
print('sin th =',s,sp.N(s),' theta deg',sp.N(sp.asin(s)*180/sp.pi),' mu =',sp.N(mu))
# 数値積分で通過時刻を再現
au_,ad_=float(au),float(ad); v0_=float(v0)
def f(t,y):
    x,v=y
    return [v, -au_ if v>0 else ad_*(-1)]
# 上り: 加速度 -au, 下り: 加速度 -ad（x 正が上向き）
def rhs(t,y):
    x,v=y; a=-au_ if v>0 else -ad_
    return [v,a]
ev=[]
for target in [0.75,0.0]:
    pass
sol=solve_ivp(rhs,[0,2.0],[0,v0_],max_step=1e-4,dense_output=True)
ts=np.linspace(0,1.6,1600001); xs=sol.sol(ts)[0]
cross=ts[np.where(np.diff(np.sign(xs-0.75))!=0)[0]]; print('times at x=0.75:',cross)
cross0=ts[1:][np.where(np.diff(np.sign(xs[1:]-0.0))!=0)[0]]; print('times at x=0:',cross0)
# 同じ点での上りと下りの速さの比 = sqrt(a_u/a_d)
H=v0_**2/(2*au_); x=0.3
print('speed ratio at x=0.3:',np.sqrt(v0_**2-2*au_*x)/np.sqrt(2*ad_*(H-x)),' sqrt(au/ad)=',np.sqrt(au_/ad_))

# 登録した答えとの照合（位置の式・運動方程式の数値積分だけを使い、最高点からの時間の比は使わない）
from scipy.optimize import brentq
def _fit(A):                                   # 上りの加速度の大きさ A を決めると、t1 で P、t2 で P から残りが決まる。t3 での位置を返す
    v=(.75+A*.25**2/2)/.25; tm=v/A; h=v*tm-A*tm**2/2
    if not .25<tm<1: return None               # 最高点は P の上りと下りの間
    B=2*(h-.75)/(1-tm)**2; return h-B*(1.5-tm)**2/2,B,v,h
_As=[A for A in np.arange(.013,400,.01) if _fit(A)]; _rs=[_fit(A)[0] for A in _As]
_rt=[brentq(lambda A:_fit(A)[0],p,q,xtol=1e-13) for p,q,u,w in zip(_As,_As[1:],_rs,_rs[1:]) if u*w<0]
assert len(_rt)==1,_rt                         # 解は1組だけ
_a1=_rt[0]; _,_a2,_v0,_h=_fit(_a1)
_S,_C=np.linalg.solve([[9.8,9.8],[9.8,-9.8]],[_a1,_a2]); _mu=_C/np.sqrt(1-_S**2)      # 運動方程式（未知数 sinθ、μcosθ）
def _pass(G,th_,mu_,v,pts):                    # 重力・垂直抗力・動摩擦力から運動を積分し、各点を通る (時刻, 速さ) を上り・下りで返す
    N=G*np.cos(th_); out=[]; t0,y0=0.,[0.,v]
    for sg in (1,-1):                          # 摩擦力は速度と逆向き
        f=lambda t,y,s=sg:[y[1],-G*np.sin(th_)-s*mu_*N]
        end=(lambda t,y:y[1]) if sg>0 else (lambda t,y:y[0]+.01*v*v/G); end.terminal=True
        evs=[(lambda t,y,p=p:y[0]-p) for p in pts]
        s=solve_ivp(f,[t0,t0+1e3],y0,events=[end]+evs,rtol=1e-11,atol=1e-13,max_step=.05*v/G)
        out.append([(s.t_events[i+1][-1],abs(s.y_events[i+1][-1][1])) for i in range(len(pts))]); t0,y0=s.t[-1],[s.y[0,-1],0.]
        if sg>0: top=(s.t[-1],s.y[0,-1])
    return out,top
(_up,_dn),_top=_pass(9.8,np.arcsin(_S),_mu,_v0,[1e-9,.75])
for _x,_y in ((_up[1][0],.25),(_dn[1][0],1.),(_dn[0][0],1.5)): assert abs(_x-_y)<1e-6,(_x,_y)   # 求めた θ・μ で記録の時刻が再現する
assert abs(_top[1]-_h)<1e-8 and _S/np.sqrt(1-_S**2)>_mu>0                                        # 最高点の距離、滑り下りる条件
_tex=[('2 a1',_a1,8.0,6),('2 a2',_a2,2.0,6),('3 速さ',_v0,4.0,6),('3 距離',_top[1],1.0,6),('4 sinθ',_S,.51,2),('4 μ',_mu,.36,2)]
for _G,_th,_m_,_v,_p,_q in ((9.8,.71,.23,3.7,.21,.48),(6.3,1.13,.87,5.9,.67,1.31)):              # (1) きりの悪い値の組2つ
    (_u,_d),_=_pass(_G,_th,_m_,_v,[_p,_q]); _b1,_b2=[_G*(np.sin(_th)+s*_m_*np.cos(_th)) for s in (1,-1)]
    _tex+=[('1 速さの比',_u[0][1]/_d[0][1],np.sqrt(_b1)/np.sqrt(_b2),6),('1 時間の比',(_u[1][0]-_u[0][0])/(_d[0][0]-_d[1][0]),np.sqrt(_b2)/np.sqrt(_b1),6)]
for _n,_c,_a,_k in _tex: assert abs(_c-_a)<=.5*10.**-_k,(_n,_c,_a)   # 名前、計算、答え、比べる小数の桁（(2)(3) は割り切れる値なので6桁）
print('丸める前：',[(t[0],float(t[1])) for t in _tex[:6]])
print('PHY-KIN-009：答えの式・数値',len(_tex),'個と一致')
