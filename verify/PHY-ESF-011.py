# J102-1: deflection plates with sinusoidal voltage, transit-time effect
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
e,m,d,V0,w,t,t0,l,Va,Dd=sp.symbols('e m d V0 omega t t0 l V_a D',positive=True)
v0=sp.sqrt(2*e*Va/m); tau=l/v0
A=e*V0/(m*d)
s=sp.symbols('s')
vx=sp.integrate(A*sp.sin(w*s),(s,t0,t))
vexit=sp.simplify(vx.subs(t,t0+tau))
xexit=sp.simplify(sp.integrate(vx,(t,t0,t0+tau)))
print('v_exit - formula:',sp.simplify(sp.expand_trig(vexit-2*A/w*sp.sin(w*tau/2)*sp.sin(w*(t0+tau/2)))))
X=xexit+vexit*Dd/v0
# D>>l approx length
Lapprox=2*2*A/w*sp.Abs(sp.sin(w*tau/2))*Dd/v0
L0=V0*l*Dd/(d*Va)
print('approx length / (L0*|sin(u)|/u):',sp.simplify((Lapprox/(L0*sp.Abs(sp.sin(w*tau/2))/(w*tau/2)))))
# at w=2pi/tau
w1=2*sp.pi/tau
Xw1=sp.simplify(X.subs(w,w1)); print('X at w1:',sp.simplify(Xw1))
amp=sp.simplify(sp.Abs(sp.diff(Xw1,t0).subs(t0,0))/w1)  # amplitude of cos/sin form
print('exact line length at w1 =',sp.simplify(2*e*V0*tau/(m*d*w1)), '=', sp.simplify((2*e*V0*tau/(m*d*w1))))
print('   in Va form:',sp.simplify((2*e*V0*tau/(m*d*w1)).subs(e,Va*0+e)), sp.simplify(sp.simplify(2*e*V0*tau/(m*d*w1))/(V0*l**2/(2*sp.pi*d*Va))))
# DC exact length
XDC=sp.simplify(A*tau**2/2+A*tau*Dd/v0); print('DC length/ (V0 l (l+2D)/(2 d Va)) =',sp.simplify(2*XDC/(V0*l*(l+2*Dd)/(2*d*Va))))
# e/m from f1
f1=sp.symbols('f1',positive=True); em=sp.solve(sp.Eq(v0, f1*l),e)[0]/m; print('e/m =',sp.simplify(em))
print('numeric e/m:', (9.4e8*0.020)**2/(2*1.0e3))
# numeric simulation of electrons with given parameters
ev,mv=1.602e-19,9.109e-31; Vav=1.0e3; lv=0.020; dv=0.010; V0v=20.0; Dv=0.30
v0v=np.sqrt(2*ev*Vav/mv); tauv=lv/v0v; print('v0',v0v,'tau',tauv,'f1',1/tauv)
def screen(wv,t0v):
    sol=solve_ivp(lambda tt,y:[y[1],ev*V0v/(mv*dv)*np.sin(wv*tt)],[t0v,t0v+tauv],[0,0],rtol=1e-12,atol=1e-20)
    xe,ve=sol.y[0,-1],sol.y[1,-1]; return xe+ve*Dv/v0v, np.max(np.abs(sol.y[0]))
for wv in [2*np.pi*1e6, np.pi/tauv, 2*np.pi/tauv]:
    T=2*np.pi/wv; t0s=np.linspace(0,T,721)
    res=[screen(wv,tt) for tt in t0s]; Xs=[r[0] for r in res]
    Lnum=max(Xs)-min(Xs)
    sub={e:ev,m:mv,d:dv,V0:V0v,w:wv,l:lv,Va:Vav,Dd:Dv}
    print('w*tau=%.3f'%(wv*tauv),' Lnum(mm)=%.5f'%(Lnum*1e3),' approx(mm)=%.5f'%(float(Lapprox.subs(sub))*1e3),' max|x| inside(mm)=%.4f'%(max(r[1] for r in res)*1e3))
print('exact at w1 formula (mm):', V0v*lv**2/(2*np.pi*dv*Vav)*1e3, ' DC exact (mm):',V0v*lv*(lv+2*Dv)/(2*dv*Vav)*1e3)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_val=lambda x,s: float(x(s) if callable(x) and not hasattr(x,'subs') else sp.sympify(x).subs(s))   # 式か関数を、値の組 s で数にする
from scipy.optimize import brentq
_vz=sp.symbols('v_z',positive=True)
_v0=sp.solve(sp.Eq(m*_vz**2/2,e*Va),_vz)[0]
_mk=lambda **z: (lambda s: {**s,'tau':s[l]/_val(_v0,s),'v_0':_val(_v0,s)})({e:z['e'],m:z['m'],Va:z['Va'],V0:z['V0'],d:z['d'],l:z['l'],Dd:z['D'],w:z['w']})
_S=[_mk(e=1.3,m=.7,Va=2.1,V0=.11,d=.43,l=.9,D=5.7,w=3.3), _mk(e=.6,m=1.9,Va=3.4,V0=.17,d=.31,l=.37,D=4.1,w=31.)]     # 2組目は U<0 になる ω
assert np.sin(_S[1][w]*_S[1]['tau']/2)<0
_gx,_gw=np.polynomial.legendre.leggauss(40)
def _out(s,wv,ta):       # 運動方程式の積分。力は電場×電気量（X1 が高電位なら電場は −x 向き、電子は +x 向き）。出口の (変位, 速度)
    tv=s['tau']; x_=tv*(_gx+1)/2; W_=_gw*tv/2; f=(-s[e])*(-s[V0]*np.sin(wv*(np.asarray(ta)[...,None]+x_))/s[d])/s[m]
    return (f*(tv-x_)*W_).sum(-1),(f*W_).sum(-1)
for _s in _S:            # 上の求積を微分方程式の数値積分と比べる
    _o=solve_ivp(lambda tt,y_:[y_[1],_s[e]*_s[V0]/(_s[m]*_s[d])*np.sin(_s[w]*tt)],[.23,.23+_s['tau']],[0,0],rtol=1e-11,atol=1e-14).y[:,-1]
    assert np.allclose(_o,_out(_s,_s[w],.23),rtol=1e-8,atol=1e-11)
    for _ta in (.1,.7): assert abs(_out(_s,_s[w],_ta)[1]-_out(_s,_s[w],np.pi/2/_s[w]-_s['tau']/2)[1]*np.sin(_s[w]*(_ta+_s['tau']/2)))<1e-12   # u=U sin ω(t0+τ/2)
_U=lambda s,wv: float(_out(s,wv,np.pi/2/wv-s['tau']/2)[1])               # sin ω(t0+τ/2)=1 のときの u
def _len(s,wv,full):     # 輝線の長さ：t0 を1周期走査した x の最大−最小
    x_,u_=_out(s,wv,np.linspace(0,2*np.pi/wv,20001)); X_=u_*s[Dd]/s['v_0']+(x_ if full else 0); return X_.max()-X_.min()
def _w1(s):              # 輝線の長さが初めて 0 になる ω（U の符号が初めて変わるところ）
    g=np.linspace(.01,12,1200)/s['tau']; f=[_U(s,x_) for x_ in g]; i=next(i for i in range(1199) if f[i]*f[i+1]<0); return brentq(lambda x_:_U(s,x_),g[i],g[i+1],xtol=1e-13)
_L0=lambda s:_len(s,1e-4/s['tau'],False)
_em=float(sp.solve(sp.Eq(_v0.subs(e,sp.Symbol('R',positive=True)*m),sp.Rational('9.4e8')*sp.Rational('2.0e-2')),sp.Symbol('R',positive=True))[0].subs(Va,1000))
print('e/m =',_em); assert abs(_em-1.7672e11)<1e6
assert float('%.1e'%((float('%.1e'%(9.4e8*.02)))**2/2e3))==float('%.1e'%_em)      # v0 を2桁に丸めても最後の桁は同じ
check(__file__, [('1','v_0',_v0), ('2','U',lambda s:_U(s,s[w])), ('3','L_0',_L0), ('4','f_1',lambda s:_w1(s)/(2*np.pi)),
                 ('4','e/m',float('%.1e'%_em)), ('5','輝線の長さ',lambda s:_len(s,_w1(s),True))], vals=_S, tol=1e-6)
_ta=sp.Symbol('tau',positive=True); _S2=[{**s,_ta:s['tau']} for s in _S]
_tex=[('3 L',lambda s:_len(s,s[w],False),4*e*V0*Dd/(m*d*w*_v0)*sp.Abs(sp.sin(w*_ta/2)),_S2),
      ('3 g',lambda s:_len(s,s[w],False)/_L0(s),sp.Abs(sp.sin(w*_ta/2)/(w*_ta/2)),_S2),
      ('5 直流との比',lambda s:_len(s,_w1(s),True)/_len(s,1e-4/s['tau'],True),l/(sp.pi*(l+2*Dd)),_S2)]
for _n,_c,_f,_vs in _tex:
    for _s in _vs: assert abs(_val(_c,_s)-_val(_f,_s))<=1e-6*abs(_val(_f,_s)), _n
print('PHY-ESF-011：記述欄の式',len(_tex),'個と一致')
