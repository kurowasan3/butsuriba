# J051-1: ball in smooth hemispherical bowl, launched horizontally (tangential) off-equilibrium
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
c,c0,w,g,R,m=sp.symbols('c c0 w g R m',positive=True)
s0sq=1-c0**2
# turning points: w*s0^2 = (1-c^2)(w + 2(c-c0)),  w=v0^2/(gR), c=cos(phi) depth=R c
print('circular w:', sp.solve(sp.diff((1-c**2)*(w+2*(c-c0))-w*s0sq,c).subs(c,c0),w))
print('reach rim (c=0):', sp.solve(sp.Eq(w*s0sq,(w+2*(0-c0))),w))
expr=sp.expand(w*s0sq-(1-c**2)*(w+2*(c-c0)))
for wv in [3]:
    e=expr.subs({c0:sp.Rational(1,2),w:wv}); print('w=',wv,sp.factor(e), sp.solve(e,c))
cs=(sp.sqrt(13)-3)/4
v2=3*g*R*sp.Rational(3,4)/(1-cs**2)
N=sp.nsimplify(sp.simplify(m*v2/R+m*g*cs)); print('v^2 top=',sp.radsimp(sp.simplify(v2)),' N=',sp.radsimp(N), float(N.subs({m:1,g:1})))
print('v2 numeric/gR', float(v2.subs({g:1,R:1})))
# numeric spherical pendulum: coords (phi from downward vertical, psi azimuth)
g_=9.8;R_=1.0
phi0=np.pi/3; v0=np.sqrt(3*g_*R_)
L=R_*np.sin(phi0)*v0  # = r_perp * v_psi  (per unit mass, /R for ang)
def f(t,y):
    ph,dph=y
    s=np.sin(ph); psid=L/(R_**2*s**2)
    return [dph, s*np.cos(ph)*psid**2 - g_/R_*s]
s=solve_ivp(f,[0,5],[phi0,0],rtol=1e-11,atol=1e-12,max_step=1e-3)
cmin=np.cos(s.y[0]).min(); print('numeric min cos phi (highest)=',cmin,' formula',(np.sqrt(13)-3)/4)
# N along path >0 check
ph=s.y[0]; v2n=(R_*s.y[1])**2+(L/(R_*np.sin(ph)))**2
Nn=v2n/R_+g_*np.cos(ph); print('min N/m =',Nn.min(),' at highest N/(mg) formula',float(N.subs({m:1,g:1})))
# rim case: c0=1/2, w=4
L2=R_*np.sin(phi0)*np.sqrt(4*g_*R_)
def f2(t,y):
    ph,dph=y; s_=np.sin(ph); psid=L2/(R_**2*s_**2); return [dph, s_*np.cos(ph)*psid**2-g_/R_*s_]
s2=solve_ivp(f2,[0,3],[phi0,0],rtol=1e-11,atol=1e-12,max_step=1e-3); print('rim case max phi(deg)=',np.degrees(s2.y[0].max()))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_g,_R,_m,_p,_v0,_v,_N,_h=sp.symbols('g R m phi_0 v_0 _v _N _h',positive=True)
_s1=sp.solve([sp.Eq(_N*sp.cos(_p),_m*_g),sp.Eq(_N*sp.sin(_p),_m*_v**2/(_R*sp.sin(_p)))],[_v,_N],dict=True)[0][_v]      # 水平面内の等速円運動
_s1=sp.sqrt(_s1**2)                                         # 速さは正
_L=lambda h,V0: V0*sp.sin(_p)*_R/sp.sqrt(_R**2-h**2)          # 速度が水平になる深さ h での速さ（鉛直軸のまわりの角運動量保存）
_en=lambda h,V0: V0**2/2-_g*_R*sp.cos(_p)-(_L(h,V0)**2/2-_g*h)      # エネルギー保存
_s2=sp.sqrt(sp.solve(_en(0,_v0),_v0)[0]**2)
_sp={_p:sp.pi/3}; _V=sp.sqrt(3*_g*_R); _y=sp.symbols('_y')
_hs=[_q for _q in sp.solve(sp.numer(sp.together(_en(_y*_R,_V).subs(_sp))),_y) if 0<_q<sp.Rational(1,2)]; assert len(_hs)==1; _h3=_hs[0]*_R
_N4=_m*_L(_h3,_V).subs(_sp)**2/_R+_m*_g*_h3/_R                # 中心向きの運動方程式
_vals=[{_g:9.8,_R:.83,_m:.6,_p:.7}, {_g:9.8,_R:1.6,_m:1.7,_p:1.2}]
check(__file__, [('1','v_0',_s1), ('2','v_0',_s2), ('3','h',_h3), ('4','垂直抗力',_N4)], vals=_vals)
_n={_g:g_,_R:R_,_m:1,_p:phi0}                                # 数値積分
assert _ok(cmin,_h3.subs(_n)) and _ok(Nn[np.argmin(np.cos(ph))],_N4.subs(_n),1e-5) and Nn.min()>0
assert _ok(4*g_*R_,_s2.subs(_n)**2) and _ok(s2.y[0].max(),np.pi/2,1e-5)            # 縁の高さにちょうど届く
_i=np.argmax(s2.y[0]); assert (np.diff(s2.y[0][_i:_i+100])<0).all() and f2(0,[np.pi/2,0])[1]<0      # そのあと下降する
L=R_*np.sin(phi0)*float(_s1.subs(_n)); assert abs(f(0,[phi0,0])[1])<1e-9              # (1) の速さでは φ が変わらない
