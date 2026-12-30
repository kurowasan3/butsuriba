# P18-1: 近日点・遠日点の曲率半径（調和平均）と近日点での衝突後の軌道
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
G,Ms,r1,r2,v1,v2,W,M,m,u=sp.symbols('G M_s r_1 r_2 v_1 v_2 W M m u',positive=True)
s=sp.solve([sp.Eq(r1*v1,r2*v2), sp.Eq(v1**2/2-G*Ms/r1, v2**2/2-G*Ms/r2)],[v1,v2],dict=True)[0]
rho1=sp.simplify((v1**2*r1**2/(G*Ms)).subs(s)); rho2=sp.simplify((v2**2*r2**2/(G*Ms)).subs(s))
print('rho1',rho1,' rho2',rho2, ' equal:',sp.simplify(rho1-rho2)==0)
print('1/rho - (1/r1+1/r2)/2 =',sp.simplify(1/rho1-(1/r1+1/r2)/2))
# 衝突後: rho' = W^2 r1^2/(G Ms), もう一方の頂点 r'
rhop=W**2*r1**2/(G*Ms)
rp=sp.simplify(1/(2/rhop-1/r1)); print("r' =",rp)
# エネルギー・面積速度で独立に解いて照合
x=sp.symbols('x',positive=True); Wx=sp.symbols('Wx',positive=True)
sol=sp.solve([sp.Eq(r1*W,x*Wx), sp.Eq(W**2/2-G*Ms/r1,Wx**2/2-G*Ms/x)],[x,Wx],dict=True)
print('energy/area solutions:',[sp.simplify(q[x]) for q in sol])
# 円軌道になる u
Wc=sp.sqrt(G*Ms/r1); uc=sp.solve(sp.Eq((M*v1-m*u)/(M+m),Wc),u)[0]; print('u circ',uc)
# 数値: 軌道を積分して曲率半径と r' を確認
GM=1.0; R1,R2=1.0,2.0; V1=np.sqrt(2*GM*R2/(R1*(R1+R2)))
def f(t,y):
    r=np.hypot(y[0],y[1]); return [y[2],y[3],-GM*y[0]/r**3,-GM*y[1]/r**3]
def curv(y):
    a=f(0,y); vx,vy=y[2],y[3]; ax,ay=a[2],a[3]; return (vx*vx+vy*vy)**1.5/abs(vx*ay-vy*ax)
y0=[R1,0,0,V1]; ev=lambda t,y:y[1]; ev.direction=-1; ev.terminal=True
r=solve_ivp(f,[1e-6,100],y0,events=ev,rtol=1e-12,atol=1e-12)
print('rho at peri',curv(np.array(y0)),'rho at aph',curv(r.y[:,-1]),'harmonic',2*R1*R2/(R1+R2),'aph dist',-r.y[0,-1])
# 衝突で速さを 0.8 V1 に
Wn=0.8*V1; y0=[R1,0,0,Wn]; r=solve_ivp(f,[1e-6,100],y0,events=ev,rtol=1e-12,atol=1e-12)
print("r' num",-r.y[0,-1],'formula',float(rp.subs({W:Wn,r1:R1,G:1,Ms:1})), ' rho\'',Wn**2, '<r1 ->A becomes aphelion')

# 登録した答えとの照合（軌道は数値積分。曲率半径は軌道の点を通る円の半径から直接求める）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
def _go(K,q,T,apse=False):                     # 状態 q から時間 T、または次の近日点・遠日点まで進めた状態
    F=lambda t,y:[y[2],y[3],*(-K*y[:2]/np.hypot(y[0],y[1])**3)]
    e_=lambda t,y:(y[0]*y[2]+y[1]*y[3]) if t>1e-6*T else 1e-9*np.sign(T)*_sg; e_.terminal=True
    _sg=np.sign(np.hypot(q[2],q[3])**2/np.hypot(q[0],q[1])-K/np.hypot(q[0],q[1])**2)     # 出発直後に遠ざかる(+)か近づく(−)か
    return solve_ivp(F,[0,T],q,method='DOP853',rtol=1e-12,atol=1e-14,events=e_ if apse else None).y[:,-1]
def _rad(K,r_,v_):                             # 端の点と、その前後（対称な2点）を通る円の半径
    y=_go(K,[r_,0,0,v_],1e-3*r_/v_); d=r_-y[0]; return (d*d+y[1]**2)/(2*d)
def _other(K,r_,v_):                           # 反対側の端の（距離, 速さ）
    y=_go(K,[r_,0,0,v_],400*r_/v_,True); return np.hypot(y[0],y[1]),np.hypot(y[2],y[3])
def _calc(s):
    K=s['G']*s['M_S']; a,b,M_,m_=s['r_1'],s['r_2'],s['M'],s['m']; vc=brentq(lambda v:v*v/a-K/a**2,1e-3,1e3,xtol=1e-15)   # vc：円運動の速さ
    v1_=brentq(lambda v:_other(K,a,v)[0]-b,1.001*vc,1.38*vc,xtol=1e-13); v2_=_other(K,a,v1_)[1]   # 遠日点が r2 になる v1
    p1,p2=_rad(K,a,v1_),_rad(K,b,v2_); assert a<p1<b and np.hypot(*_go(K,[a,0,0,v1_],.01*a/v1_)[:2])>a      # r1<ρ<r2、A の直後に遠ざかる
    w=lambda u_:brentq(lambda W_:M_*v1_-m_*u_-(M_+m_)*W_,-1e3,1e3,xtol=1e-15)   # 運動量保存
    W_=w(s['u']); assert 0<W_<vc and m_*s['u']<M_*v1_
    up=[(k,_other(K,a,k*vc)[0]<a) for k in (.15,.4,.7,.9,.99,1.01,1.1,1.3,1.38)]; assert all(q==(k<1) for k,q in up)   # A が遠日点になるのは W<vc だけ
    dr=lambda W_:np.hypot(*_go(K,[a,0,0,W_],a/vc)[:2])/a-1                      # しばらく後の距離の変化。円軌道なら 0
    wb=brentq(dr,.5*vc,1.3*vc,xtol=1e-14); uc=brentq(lambda u_:dr(w(u_)),0,M_*v1_/m_*.9,xtol=1e-13); assert uc>0
    return dict(v1=v1_,v2=v2_,p1=p1,p2=p2,W=W_,pp=_rad(K,a,W_),rp=_other(K,a,W_)[0],uc=uc,wb=wb)
_sets=[{'G':1.3,'M_S':2.1,'r_1':.87,'r_2':1.9,'M':3.7,'m':.31,'u':4.1},{'G':.7,'M_S':3.3,'r_1':1.21,'r_2':3.4,'M':2.3,'m':.17,'u':6.3}]
_res=[_calc(s) for s in _sets]
for s,q in zip(_sets,_res): s.update({'v_1':q['v1'],'v_2':q['v2'],'W':q['W'],"ρ'":q['pp']})
_f=lambda k:(lambda s:_res[[a['G'] for a in _sets].index(s['G'])][k])
check(__file__, [('1','ρ_1',_f('p1')),('1','ρ_2',_f('p2')),('2','ρ',_f('p1')),('3','W',_f('W')),('3',"ρ'",_f('pp')),('4',"r'",_f('rp')),('5','u',_f('uc'))], vals=_sets, tol=1e-5)
for s,q in zip(_sets,_res):
    _K,_a,_b=s['G']*s['M_S'],s['r_1'],s['r_2']
    _tex=[('1 ρ1=ρ2',q['p1'],q['p2']),('1 r1v1=r2v2',_a*q['v1'],_b*q['v2']),('2 1/ρ',1/q['p2'],(1/_a+1/_b)/2),('3 境目の W',q['wb'],np.sqrt(_K/_a))]
    for _n,_p,_v in _tex: assert abs(_p-_v)<=1e-5*abs(_v),(_n,_p,_v)
print('PHY-GRV-004：記述の式',len(_tex),'個と一致  1組目の ρ1,ρ2,ρ\',r\',u =',*[round(_res[0][k],6) for k in ('p1','p2','pp','rp','uc')])
