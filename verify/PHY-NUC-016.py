# J148-1 検証: 衝突径数をもつα粒子の最接近距離と原子核に触れる断面積
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
r,b,d,K=sp.symbols('r b d K',positive=True)
# エネルギー: K = K b^2/r^2 + K d/r
rmin=sp.solve(sp.Eq(K, K*b**2/r**2 + K*d/r), r); print('rmin',rmin)
rm=[s for s in rmin if s.subs({b:1,d:1})>0][0]
print('b for rmin=2d:',sp.solve(sp.Eq(rm,2*d),b))
RN=sp.symbols('R_N',positive=True)
print('b_max^2:',sp.solve(sp.Eq(rm,RN),b))
# 数値軌道: m=1, K=1(v0=sqrt2), d=1 -> k*Q*q = K*d = 1
def num_rmin(bb):
    m=1;C=1.0;r0=np.hypot(20000,bb);v0=np.sqrt(2*(1-C/r0))  # 全エネルギーをちょうど K=1 にそろえる
    def f(t,y):
        rr=np.hypot(y[0],y[1]); return [y[2],y[3],C*y[0]/rr**3,C*y[1]/rr**3]
    y0=[-20000,bb,v0,0]
    s=solve_ivp(f,[0,30000],y0,rtol=1e-10,atol=1e-12,max_step=1.0, dense_output=True)
    tt=np.linspace(0,30000,3000001); xy=s.sol(tt); return np.min(np.hypot(xy[0],xy[1]))
    return np.min(np.hypot(s.y[0],s.y[1]))
for bb in [0.0,0.5,np.sqrt(2),3.0]:
    print('b',bb,'num',num_rmin(bb),'theory',(1+np.sqrt(1+4*bb**2))/2)

# ---- new (5): finite nuclear mass (recoil) ----
m_,M_,v0,UN=sp.symbols('m M v_0 U_N',positive=True)
V=m_*v0/(m_+M_); Kv=m_*v0**2/2
print('KE at closest (head-on) / K =',sp.simplify((m_+M_)*V**2/2/Kv))
print('relative KE 1/2 mu v0^2 / K =',sp.simplify(m_*M_/(m_+M_)*v0**2/2/Kv))
sigma=sp.pi*RN**2*(1-(1+m_/M_)*UN/K)
print('sigma M->oo:',sp.limit(sigma,M_,sp.oo))
# numerical two-body check: nucleus free (mass M), alpha mass m; find minimum separation vs theory
def two_body_rmin(mm,MM,bb,C=1.0,Kin=1.0):
    v0=np.sqrt(2*Kin/mm); X=4000.0
    def f(t,y):
        dx=y[0]-y[2]; dy=y[1]-y[3]; rr=np.hypot(dx,dy); F=C/rr**3
        return [y[4],y[5],y[6],y[7], F*dx/mm, F*dy/mm, -F*dx/MM, -F*dy/MM]
    y0=[-X,bb,0,0,v0,0,0,0]
    s=solve_ivp(f,[0,2*X/v0],y0,rtol=1e-10,atol=1e-12,max_step=0.5,dense_output=True)
    tt=np.linspace(0,2*X/v0,1000001); Y=s.sol(tt); return np.min(np.hypot(Y[0]-Y[2],Y[1]-Y[3]))
mm,MM=1.0,3.0; Kin=1.0; C=1.0
Krel=MM/(mm+MM)*Kin; dp=C/Krel
for bb in [0.0,1.0,2.5]:
    print(' two-body b=',bb,' num rmin',two_body_rmin(mm,MM,bb),' theory',(dp+np.sqrt(dp**2+4*bb**2))/2)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
def _cmp(tab):                           # 記述欄の式・数値：名前、計算、答え、値の組
    for nm,c,w,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_)), nm
_k0,_Z,_e=sp.symbols('k_0 Z e',positive=True); _dv=sp.solve(sp.Eq(K,2*_k0*_Z*_e**2/r),r)[0]     # 正面衝突：最接近で速さ 0
_b2=sp.symbols('b2'); _w=sp.symbols('w',positive=True)
_U=UN*RN/r                                                                 # 位置エネルギー 2k0Ze^2/r
# 原子核が動かない場合：角運動量 b v0=r u、エネルギー保存、r=R_N で最接近
_v2=2*K/m_; _s4=sp.pi*sp.solve(sp.Eq(K,(m_*_v2*_b2/r**2/2+_U).subs(r,RN)),_b2)[0]
# 2粒子の場合：重心の速度は一定、最接近では相対速度 u=b v0/r が2粒子を結ぶ線に垂直。運動エネルギーは2粒子の速度から直接足す
_V=m_*sp.sqrt(_v2)/(m_+M_)
_Kc=lambda u2: m_/2*(_V**2+(M_/(m_+M_))**2*u2)+M_/2*(_V**2+(m_/(m_+M_))**2*u2)   # u と V のなす角の項は2粒子で打ち消し合う
_s5=sp.pi*sp.solve(sp.Eq(K,_Kc(_v2*_b2/RN**2)+UN),_b2)[0]
_vs=[{K:3.7,UN:1.3,RN:.8,m_:1.1,M_:5.3,b:.9,d:1.7,_k0:1.9,_Z:7,_e:.31},{K:9.1,UN:2.2,RN:2.3,m_:.7,M_:1.6,b:2.4,d:.6,_k0:.8,_Z:3,_e:1.2}]
check(__file__, [('1','d',_dv), ('2','r_min',rm), ('3','b',sp.solve(sp.Eq(rm,2*d),b)[0]), ('4','σ',_s4), ('5','(ii) σ',_s5)], vals=_vs)
_Kc5=sp.solve(sp.Eq(_s5,0),K)[0]; _Kc4=sp.solve(sp.Eq(_s4,0),K)[0]         # b_max=0 になる K
_tab=[('2 速さの比 b/r_min',sp.sqrt(1-d/rm),b/rm,_vs), ('2 速さの比',sp.sqrt(1-d/rm),2*b/(d+sp.sqrt(d**2+4*b**2)),_vs), ('4 K の条件',_Kc4,UN,_vs),
      ('4 b_max',sp.sqrt(_s4/sp.pi).subs(UN,K*d/RN),RN*sp.sqrt(1-d/RN),[{K:3.7,RN:2.8,d:1.7,m_:1.1},{K:9.1,RN:2.3,d:.6,m_:.7}]),
      ('5 (i) K の条件',_Kc5,(1+m_/M_)*UN,_vs), ('5 (i) 共通の速度',sp.solve(sp.Eq(m_*v0,(m_+M_)*_w),_w)[0],m_*v0/(m_+M_),[{**q,v0:1.7} for q in _vs]),
      ('5 (i) 残る運動エネルギー',_Kc(0),m_/(m_+M_)*K,_vs), ('5 (i) 使えるエネルギー',K-_Kc(0),M_/(m_+M_)*K,_vs), ('5 (ii) M→∞',sp.limit(_s5,M_,sp.oo),sp.pi*RN**2*(1-UN/K),_vs)]
_cmp(_tab)
assert all(_s5.subs({**q,K:float(_Kc5.subs(q))*z})*(z-1)>0 and _s4.subs({**q,K:float(_Kc4.subs(q))*z})*(z-1)>0 for q in _vs for z in (.9,1.1)) and all(_Kc5.subs(q)>_Kc4.subs(q) for q in _vs)
# 数値の軌道（最接近で止める。全エネルギーと角運動量を無限遠の値にそろえる）
def _orb(mm,MM,bb,C=1.,Kin=1.):                                            # MM=None なら原子核は動かない。戻り値：最接近距離、α の速さ/v0
    v=np.sqrt(2*Kin/mm); red=mm if MM is None else mm*MM/(mm+MM); X=60.
    def eqs(p):                                                            # 相対速度 vr、相対位置の y=yy：エネルギーと角運動量
        return np.sqrt(v*v-2*C/(red*np.hypot(X,p)))
    yy=bb
    for _ in range(60): yy=bb*v/eqs(yy)
    vr=eqs(yy); im=0. if MM is None else 1/MM; V=0. if MM is None else mm*v/(mm+MM); fa=1. if MM is None else MM/(mm+MM)
    def f(t,y):
        dx,dy=y[0]-y[2],y[1]-y[3]; F=C/np.hypot(dx,dy)**3
        return [y[4],y[5],y[6],y[7],F*dx/mm,F*dy/mm,-F*dx*im,-F*dy*im]
    ev=lambda t,y:(y[0]-y[2])*(y[4]-y[6])+(y[1]-y[3])*(y[5]-y[7]); ev.terminal=True; ev.direction=1
    s=solve_ivp(f,[0,1e3],[-X,yy,0,0,V+fa*vr,0,V-(1-fa)*vr,0],events=ev,rtol=1e-11,atol=1e-12,method='DOP853').y[:,-1]
    return np.hypot(s[0]-s[2],s[1]-s[3]),np.hypot(s[4],s[5])/v
for _bb in (.5,np.sqrt(2),3.):
    _q=_orb(1.,None,_bb); _r0=float(rm.subs({b:_bb,d:1})); assert _ok(_q[0],_r0) and _ok(_q[1],_bb/_r0)
for _mm,_MM,_RR,_KK in ((1.,3.,2.1,1.),(.7,1.6,1.4,2.3)):                    # 断面積の端の b で、最接近距離がちょうど R_N
    _bm=float(sp.sqrt(_s5/sp.pi).subs({m_:_mm,M_:_MM,RN:_RR,K:_KK,UN:1/_RR})); assert _ok(_orb(_mm,_MM,_bm,1.,_KK)[0],_RR)
print('PHY-NUC-016：答えの式',len(_tab),'個と一致')
