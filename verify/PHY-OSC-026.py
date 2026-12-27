# T20241-1 ベルト上のばねで結ばれた2物体：重心の等速運動と固着
import sympy as sp, numpy as np, random
from scipy.integrate import solve_ivp, trapezoid
M,m,k,g,th,V,u,t,ell=sp.symbols('M m k g theta V u t ell',positive=True)
def zero(e,n=6):
    f=sp.lambdify([M,m,k,g,th,V,u,t,ell],e,'numpy'); mx=0
    for _ in range(n):
        a=[random.uniform(.5,2) for _ in range(4)]+[random.uniform(.1,1.2)]+[random.uniform(.5,2) for _ in range(4)]
        mx=max(mx,abs(f(*a)))
    return mx
d0=m*g*sp.sin(th)/k
mup=(M+m)*sp.tan(th)/M
w=sp.sqrt(k*(M+m)/(M*m)); vG=m*u/(M+m)
xA=(ell+d0)+vG*t-vG*sp.sin(w*t)/w
xB=vG*t+(u-vG)*sp.sin(w*t)/w
st=(xA-xB)-ell
print('ODE A resid',zero(M*xA.diff(t,2)-(-M*g*sp.sin(th)+mup*M*g*sp.cos(th)-k*st)))
print('ODE B resid',zero(m*xB.diff(t,2)-(-m*g*sp.sin(th)+k*st)))
print('IC',zero(xA.diff(t).subs(t,0)),zero(xB.diff(t).subs(t,0)-u))
vA=xA.diff(t); vB=xB.diff(t)
print('vA=vG(1-cos)',zero(vA-vG*(1-sp.cos(w*t))),' vG const',zero((M*vA+m*vB)/(M+m)-vG))
sub={u:(M+m)*V/m}; t1=sp.pi/(2*w)
print('vA(t1)=V',zero(vA.subs(sub).subs(t,t1)-V),' vB(t1)=V',zero(vB.subs(sub).subs(t,t1)-V))
Delta=V*sp.sqrt(M*(M+m)/(m*k))
print('stretch(t1)=d0-Delta',zero(st.subs(sub).subs(t,t1)-(d0-Delta)))
# 滑り距離 = ∫(V-vA)dt = V/w
slide=(V*t-(xA-(ell+d0))).subs(sub).subs(t,t1)
print('slide=V/w',zero(slide-V/w))
mu_min=mup+k*Delta/(M*g*sp.cos(th))
print('mu_min =',sp.simplify(mu_min))
# 数値（状態切り替えを含む直接シミュレーション）
Mn,mn,kn,gn,thn,Vn=2.0,1.0,50.0,9.8,0.3,0.4
mupn=(Mn+mn)*np.tan(thn)/Mn; wn=np.sqrt(kn*(Mn+mn)/(Mn*mn)); Dn=Vn*np.sqrt(Mn*(Mn+mn)/(mn*kn))
d0n=mn*gn*np.sin(thn)/kn; ln=1.0
def rhs(tt,y,stuck):
    xa,xb,va,vb=y; F=kn*((xa-xb)-ln); aB=(-mn*gn*np.sin(thn)+F)/mn
    if stuck: return [Vn,vb,0.0,aB]
    fr=mupn*Mn*gn*np.cos(thn)*np.sign(Vn-va)
    return [va,vb,(-Mn*gn*np.sin(thn)+fr-F)/Mn,aB]
def ev(tt,y,stuck): return y[2]-Vn
ev.terminal=True; ev.direction=1
s1=solve_ivp(rhs,[0,5],[ln+d0n,0,0,(Mn+mn)*Vn/mn],args=(False,),events=ev,rtol=1e-10,atol=1e-12,max_step=2e-3)
t1n=s1.t[-1]; y1=s1.y[:,-1]
print('t1',t1n,np.pi/(2*wn),' vB(t1)',y1[3],' stretch',(y1[0]-y1[1])-ln,d0n-Dn)
print('slide',trapezoid(Vn-s1.y[2],s1.t),Vn/wn,' heat',mupn*Mn*gn*np.cos(thn)*Vn/wn)
s2=solve_ivp(rhs,[t1n,t1n+3],y1,args=(True,),rtol=1e-10,atol=1e-12,max_step=2e-3)
fneed=Mn*gn*np.sin(thn)+kn*((s2.y[0]-s2.y[1])-ln)
print('needed static friction max/min',fneed.max(),fneed.min(),' theory',(Mn+mn)*gn*np.sin(thn)+kn*Dn,(Mn+mn)*gn*np.sin(thn)-kn*Dn)
print('mu_min num',float(mu_min.subs({M:Mn,m:mn,k:kn,g:gn,th:thn,V:Vn})),' =',fneed.max()/(Mn*gn*np.cos(thn)))
uc=(Mn+mn)*Vn/(2*mn)
for f in [0.95,1.05]:
    s=solve_ivp(rhs,[0,3],[ln+d0n,0,0,f*uc],args=(False,),events=ev,rtol=1e-10,atol=1e-12,max_step=2e-3)
    print('u/uc',f,'reach V?',len(s.t_events[0])>0,'max vA/V',s.y[2].max()/Vn)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_d,_mu,_q=sp.symbols('_d _mu _q',positive=True)
_s=sp.solve([sp.Eq(k*_d,m*g*sp.sin(th)),sp.Eq(_mu*M*g*sp.cos(th),M*g*sp.sin(th)+k*_d)],[_d,_mu],dict=True)[0]; _d0,_mp=_s[_d],_s[_mu]      # B と A のつり合い
_FA=-M*g*sp.sin(th)+_mp*M*g*sp.cos(th)-k*(_d0+_q); _FB=-m*g*sp.sin(th)+k*(_d0+_q)       # 滑っている間の力（_q：つり合いからの伸び）
assert all(abs(float((_FA+_FB).subs({M:1.3,m:.7,k:21,g:9.8,th:_a,_q:.13})))<1e-9 for _a in (.3,.8))      # 外力の合力 0 → 重心は等速
_vG=m*u/(M+m); _w=sp.sqrt(sp.simplify(-sp.diff(_FA/M-_FB/m,_q)))                         # 運動量保存、伸びの式 q''=-w^2 q
_qt=-u/_w*sp.sin(_w*t); _qd=sp.diff(_qt,t)                                              # q(0)=0, q'(0)=-u
_vA=_vG+m/(M+m)*_qd; _vB=_vG-M/(M+m)*_qd
_uc=sp.solve(sp.Eq(_vA.subs(t,sp.pi/_w),V),u)[0]                                        # v_A の最大値が V
_u5={u:(M+m)*V/m}; _t1=sp.acos(sp.simplify(1-V/_vG.subs(_u5)))/_w                         # v_A = v_G(1-cos wt) = V
_Q=sp.integrate(_mp*M*g*sp.cos(th)*(V-_vA.subs(_u5)),(t,0,_t1))                           # 摩擦力 × 滑った速さ
_vals=[{M:1.7,m:.6,k:23,g:9.8,th:.37,V:.8,u:1.1,t:.13}, {M:.9,m:1.4,k:51,g:9.8,th:.71,V:.45,u:2.3,t:.29}]
for _v in _vals: assert _ok(_vA.subs(_u5).subs(t,_t1).subs(_v),V.subs(_v))
check(__file__, [('1','d_0',_d0), ('1',"μ'",_mp), ('2','v_G',_vG), ('4','u_c',_uc), ('5','t_1',_t1), ('5','B の速度',_vB.subs(_u5).subs(t,_t1))], vals=_vals)
_q1=_qt.subs(_u5).subs(t,_t1)                                                           # 固着後、B はベルトに対して静止から振幅 |q1| で振動
_mm=(M*g*sp.sin(th)+k*(_d0-_q1))/(M*g*sp.cos(th))                                       # 必要な静止摩擦力の最大
_W=sp.sqrt(k*(M+m)/(M*m))
_tex=[('3 vA',_vA,m*u/(M+m)*(1-sp.cos(_W*t))), ('5 Q',_Q,(M+m)*g*V*sp.sin(th)*sp.sqrt(M*m/(k*(M+m)))),
      ('6 mu',_mm,(M+m)*sp.tan(th)/M+V/(g*sp.cos(th))*sp.sqrt(k*(M+m)/(M*m)))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
_num={M:Mn,m:mn,k:kn,g:gn,th:thn,V:Vn}                       # 数値積分
assert _ok(t1n,_t1.subs(_num),1e-5) and _ok(y1[3],Vn,1e-5) and _ok(mupn*Mn*gn*np.cos(thn)*trapezoid(Vn-s1.y[2],s1.t),_Q.subs(_num),1e-4)
assert _ok(np.abs(fneed).max()/(Mn*gn*np.cos(thn)),_mm.subs(_num),1e-5)
for _c,_r in [(.99,False),(1.01,True)]:                      # u_c の前後で V に達するか
    _fr=mupn*Mn*gn*np.cos(thn)                               # 滑っている間の動摩擦力（一定）
    _so=solve_ivp(lambda tt,y: [y[2],y[3],(-Mn*gn*np.sin(thn)+_fr-kn*(y[0]-y[1]-ln))/Mn,(-mn*gn*np.sin(thn)+kn*(y[0]-y[1]-ln))/mn],
                  [0,1],[ln+d0n,0,0,_c*float(_uc.subs(_num))],rtol=1e-9,atol=1e-11,max_step=5e-3)
    assert (_so.y[2].max()>Vn)==_r
