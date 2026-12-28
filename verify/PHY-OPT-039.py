# S0403-1 rotating liquid lens: symbolic + exact ray tracing
import sympy as sp, numpy as np
from scipy.optimize import brentq
w,g,n,H,R,r,z0=sp.symbols('omega g n H R r z0',positive=True)
# (1) volume conservation
z=z0+w**2*r**2/(2*g)
V=sp.integrate(2*sp.pi*r*z,(r,0,R))
z0s=sp.solve(sp.Eq(V,sp.pi*R**2*H),z0)[0]
print('z0 =',sp.simplify(z0s))
f1=g/((n-1)*w**2); D=f1+z0s/n
print('D =',sp.simplify(D)); print('dD/d(w^2)=',sp.simplify(sp.diff(D.subs(w,sp.sqrt(sp.Symbol('W',positive=True))),sp.Symbol('W'))))
wc2=4*g*H/R**2; print('D at wc:',sp.simplify(D.subs(w,sp.sqrt(wc2))))
# numeric exact ray trace
gv,nv,Hv,Rv,wv=9.8,1.33,0.05,0.10,6.0
z0v=Hv-wv**2*Rv**2/(4*gv)
def surf(x): return z0v+wv**2*x**2/(2*gv)
def slope(x): return wv**2*x/gv
def refract(d,nrm,n1,n2):
    d=d/np.linalg.norm(d); nrm=nrm/np.linalg.norm(nrm)
    c=-np.dot(nrm,d)
    if c<0: nrm=-nrm; c=-c
    k=n1/n2; s=1-k*k*(1-c*c)
    return k*d+(k*c-np.sqrt(s))*nrm
f1v=gv/((nv-1)*wv**2)
# from below: ray up at x, exits surface; back-extend to axis
for x in [1e-3,3e-3]:
    p=np.array([x,surf(x)]); nrm=np.array([-slope(x),1.0])
    d=refract(np.array([0,1.0]),nrm,nv,1.0)
    t=-p[0]/d[0]; zc=p[1]+t*d[1]
    print('below: x=',x,' F below vertex =',z0v-zc,' theory',f1v)
# from above
for x in [1e-3,3e-3]:
    p=np.array([x,surf(x)]); nrm=np.array([-slope(x),1.0])
    d=refract(np.array([0,-1.0]),nrm,1.0,nv)
    t=-p[1]/d[1]; pb=p+t*d
    d2=refract(d,np.array([0,1.0]),nv,1.0)
    tt=-pb[0]/d2[0]; zc=pb[1]+tt*d2[1]
    print('above: x=',x,' Fprime above bottom =',zc,' theory',f1v+z0v/nv)
print('wc2',4*gv*Hv/Rv**2,' w^2',wv**2)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_sl,_zz=sp.symbols('sl zz')
_dz=sp.solve(sp.Eq(1*w**2*r+_sl*(-g),0),_sl)[0]            # 水面の向き (1,傾き) ⊥ 遠心力＋重力 (ω²r,-g)
_zr=_zz+sp.integrate(_dz,(r,0,r)); _zr=_zr.subs(_zz,sp.solve(sp.Eq(sp.integrate(2*sp.pi*r*_zr,(r,0,R)),sp.pi*R**2*H),_zz)[0])      # 水の体積は変わらない
def _axis(s_,down,x_=1e-5):                                # 鉛直な光線を、スネルの法則で水面（と底）を通し、逆に延長して軸と交わる高さ
    f_=sp.lambdify(r,[_zr.subs({k_:v_ for k_,v_ in s_.items() if k_!=r}),_dz.subs({k_:v_ for k_,v_ in s_.items() if k_!=r})])
    z_,m_=f_(x_); p_=np.array([x_,z_]); N_=np.array([-m_,1.])
    if not down:
        d_=refract(np.array([0,1.]),N_,s_[n],1.); return p_[1]-p_[0]/d_[0]*d_[1], f_(0)[0]
    d_=refract(np.array([0,-1.]),N_,1.,s_[n]); q_=p_-p_[1]/d_[1]*d_; e_=refract(d_,np.array([0,1.]),s_[n],1.)
    assert q_[0]>=x_ and e_[1]<0                             # 外へ広がって底の下へ出る
    return q_[1]-q_[0]/e_[0]*e_[1], f_(0)[0]
def _Of(s_): a_,o_=_axis(s_,False); return o_-a_
_wc=sp.solve(_zr.subs(r,0),w); assert len(_wc)==1; _wc=_wc[0]      # 軸上の水深が 0 になる ω
_v39=[{g:9.8,n:1.33,H:.071,R:.113,r:.047,w:6.3},{g:9.8,n:1.47,H:.123,R:.161,r:.089,w:9.1}]
_Dmin=lambda s_: _axis({**s_,w:float(_wc.subs(s_))},True)[0]
check(__file__, [('1','dz/dr',_dz), ('1','z(r)',_zr), ('2','O からの距離',_Of), ('3','D',lambda s_:_axis(s_,True)[0]), ('4','D の下限',_Dmin)], vals=_v39)
for _s in _v39:
    _w0=float(_wc.subs(_s)); assert abs(_w0/(2*np.sqrt(_s[g]*_s[H])/_s[R])-1)<1e-9 and _s[w]<_w0      # (1) の条件
    assert float(_zr.subs({**_s,r:0,w:.99*_w0}))>0>float(_zr.subs({**_s,r:0,w:1.01*_w0}))
    _Ds=[_axis({**_s,w:_w0*q_},True)[0] for q_ in np.linspace(.05,1,40)]; assert np.all(np.diff(_Ds)<0)      # D は単調に減少
    assert abs(_Dmin({**_s,g:1.62})/_Dmin(_s)-1)<1e-6                       # 下限は g によらない
    for _x in (1e-3,2e-3):                                 # 近軸近似のずれは r^2 の程度
        assert abs(_axis(_s,True,_x)[0]/_axis(_s,True)[0]-1)<5*(_x*_s[w]**2/_s[g])**2+1e-9
