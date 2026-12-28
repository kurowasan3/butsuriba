# Q117-1: uniformly charged rod; ellipses with foci at the ends are equipotentials; bead on elliptic wire
import numpy as np, sympy as sp
from scipy.integrate import quad
k=lam=1.0; c=1.0; a=1.6; b=np.sqrt(a**2-c**2)
def E(P):
    fx=quad(lambda x:k*lam*(P[0]-x)/((P[0]-x)**2+P[1]**2)**1.5,-c,c,epsabs=1e-12,limit=200)[0]
    fy=quad(lambda x:k*lam*P[1]/((P[0]-x)**2+P[1]**2)**1.5,-c,c,epsabs=1e-12,limit=200)[0]
    return np.array([fx,fy])
def V(P): return quad(lambda x:k*lam/np.hypot(P[0]-x,P[1]),-c,c,epsabs=1e-12,limit=200)[0]
# bisector & arc formula at arbitrary C
C=np.array([0.5,0.8]); A=np.array([-c,0]); B=np.array([c,0])
ua=(A-C)/np.linalg.norm(A-C); ub=(B-C)/np.linalg.norm(B-C); bis=-(ua+ub); bis/=np.linalg.norm(bis)
EC=E(C); gam=np.arccos(np.dot(ua,ub))
print('E dir',EC/np.linalg.norm(EC),' bisector(away)',bis,' |E|',np.linalg.norm(EC),' 2k lam sin(gam/2)/d',2*k*lam*np.sin(gam/2)/C[1])
# equipotential on ellipse
ts=np.linspace(0.01,np.pi-0.01,7)
print('V on ellipse',[round(V(np.array([a*np.cos(t),b*np.sin(t)])),10) for t in ts],' theory',k*lam*np.log((a+c)/(a-c)))
# E at minor/major ends
print('E minor',np.linalg.norm(E(np.array([0,b]))),' theory',2*k*lam*c/(a*b))
print('E major',np.linalg.norm(E(np.array([a,0]))),' theory',2*k*lam*c/b**2)
# bead: charge -q, mass m; speed constant; normal force
m=1.0;q=1.0
v2=2*k*lam*q*c*a/(m*b**2)    # wire force zero at minor end
rc_minor=a**2/b; rc_major=b**2/a
print('force minor',m*v2/rc_minor-q*np.linalg.norm(E(np.array([0,b]))))
Nmaj=m*v2/rc_major-q*np.linalg.norm(E(np.array([a,0]))); print('N major',Nmaj,' theory',2*k*lam*q*c**3/b**4)
# simulate bead constrained on ellipse to confirm constant speed (tangential force zero)
def tang(t):
    P=np.array([a*np.cos(t),b*np.sin(t)]); T=np.array([-a*np.sin(t),b*np.cos(t)]); T/=np.linalg.norm(T)
    return np.dot(-q*E(P),T)
print('max tangential force',max(abs(tang(t)) for t in np.linspace(0,2*np.pi,25)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.integrate import solve_ivp
_gx,_gw=np.polynomial.legendre.leggauss(80)
def _E(P,s,x1,x2):                      # x1<x<x2 の棒を細かく分けたクーロン電場の和
    x=(x1+x2)/2+(x2-x1)/2*_gx; w=(x2-x1)/2*_gw; r3=((P[0]-x)**2+P[1]**2)**1.5
    return s['k']*s['lambda']*np.array([(w*(P[0]-x)/r3).sum(),(w*P[1]/r3).sum()])
def _EC(s,foot):                        # ∠ACB=γ，距離 d の点 C（原点の上）。foot：垂線から A の側に張る角の割合
    a1=-foot*s['gamma']; a2=a1+s['gamma']; assert abs(a1)<np.pi/2 and abs(a2)<np.pi/2
    x1,x2=s['d']*np.tan(a1),s['d']*np.tan(a2); C=np.array([0,s['d']]); e=_E(C,s,x1,x2)
    b=sum((C-np.array([x,0]))/np.hypot(x,s['d']) for x in (x1,x2)); assert abs(np.cross(np.append(e,0),np.append(b,0))[2])<1e-9*np.hypot(*e)*np.hypot(*b) and e@b>0   # 二等分線の向きで棒から遠ざかる
    n=7; al=np.linspace(a1,a2,n+1)
    for i in range(n):                  # 棒の部分と，同じ視角の円弧の部分の電場が等しい
        t=(al[i]+al[i+1])/2+(al[i+1]-al[i])/2*_gx; w=(al[i+1]-al[i])/2*_gw*s['d']
        arc=s['k']*s['lambda']/s['d']**2*np.array([-(w*np.sin(t)).sum(),(w*np.cos(t)).sum()])
        assert np.allclose(arc,_E(C,s,s['d']*np.tan(al[i]),s['d']*np.tan(al[i+1])),rtol=1e-9,atol=1e-12)
    return np.hypot(*e)
_vals=[{'k':2.1,'lambda':.7,'d':.83,'gamma':1.13,'a':1.7,'c':1.1,'q':.6,'m':1.3},{'k':.9,'lambda':1.6,'d':1.9,'gamma':1.9,'a':2.3,'c':.8,'q':1.4,'m':.37}]
for _s in _vals: assert max(abs(_EC(_s,f)/_EC(_s,.5)-1) for f in (.2,.35,.7,.8))<1e-9        # C が棒の真横になくても同じ
assert abs(_EC({**_vals[0],'gamma':.4},-1.2)/_EC({**_vals[0],'gamma':.4},.5)-1)<1e-9          # 垂線の足が棒の外でも同じ
check(__file__, [('1','電場の大きさ',lambda s:_EC(s,.35))], vals=_vals)
_b=lambda s:(s['a']**2-s['c']**2)**.5
_Eel=lambda s,t:_E(np.array([s['a']*np.cos(t),_b(s)*np.sin(t)]),s,-s['c'],s['c'])
def _rho(s,t):                          # 楕円の曲率半径（媒介変数の微分から）
    a_,b_=s['a'],_b(s); return (a_*a_*np.sin(t)**2+b_*b_*np.cos(t)**2)**1.5/abs(a_*np.sin(t)*b_*np.sin(t)+b_*np.cos(t)*a_*np.cos(t))
def _nin(s,t): n=-np.array([np.cos(t)/s['a'],np.sin(t)/_b(s)]); return n/np.hypot(*n)
def _v0(s): return (s['q']*np.hypot(*_Eel(s,np.pi/2))*_rho(s,np.pi/2)/s['m'])**.5             # D で針金の力が 0
def _N(s,t,v): return s['m']*v*v/_rho(s,t)+s['q']*_Eel(s,t)@_nin(s,t)                          # 針金の力（内向き正）
_tex=[('3 E_D',lambda s:np.hypot(*_Eel(s,np.pi/2)),lambda s:2*s['k']*s['lambda']*s['c']/(s['a']*_b(s))),      # 記述欄の式（名前、計算、答え）
      ('3 E_E',lambda s:np.hypot(*_Eel(s,0.)),lambda s:2*s['k']*s['lambda']*s['c']/_b(s)**2),
      ('4 v0',_v0,lambda s:(2*s['k']*s['lambda']*s['q']*s['c']*s['a']/s['m'])**.5/_b(s)),
      ('4 N_E',lambda s:_N(s,0.,_v0(s)),lambda s:2*s['k']*s['lambda']*s['q']*s['c']**3/_b(s)**4)]
for _n,_c,_f in _tex:
    for _s in _vals: assert abs(_c(_s)/_f(_s)-1)<1e-6, _n
for _s in _vals:
    assert abs(_rho(_s,np.pi/2)-_s['a']**2/_b(_s))<1e-9 and abs(_rho(_s,0.)-_b(_s)**2/_s['a'])<1e-9
    _sp=lambda t:np.hypot(_s['a']*np.sin(t),_b(_s)*np.cos(t)); _tg=lambda t:np.array([-_s['a']*np.sin(t),_b(_s)*np.cos(t)])/_sp(t)
    _o=solve_ivp(lambda t,y:[y[1]/_sp(y[0]),-_s['q']*_Eel(_s,y[0])@_tg(y[0])/_s['m']],[0,1e3],[np.pi/2,-_v0(_s)],events=[(lambda f:(setattr(f,'terminal',True),f)[1])(lambda t,y:y[0]+1.5*np.pi)],rtol=1e-9,atol=1e-11)
    assert _o.status==1 and abs(_o.y[1]/-_v0(_s)-1).max()<1e-7                                # 針金に沿う運動方程式で一周しても速さは一定
    _T=np.linspace(0,2*np.pi,181); _n=[_N(_s,t,_v0(_s)) for t in _T]; assert min(_n)>-1e-9 and np.argmax(_n) in (0,90,180)   # 針金の力は内向き，D で 0，E で最大
assert max(abs(V(np.array([a*np.cos(t),b*np.sin(t)]))-k*lam*np.log((a+c)/(a-c))) for t in ts)<1e-9     # 楕円は等電位
