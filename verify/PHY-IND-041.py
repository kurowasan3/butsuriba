# Q176-1 rotating ring in Earth's horizontal field, compass at centre, with self-inductance
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
a,R,L,w,Bh,mu,t=sp.symbols('a R L omega B_h mu0 t',positive=True)
phi=sp.atan(w*L/R); Z=sp.sqrt(R**2+w**2*L**2); S=sp.pi*a**2
I=Bh*S*w/Z*sp.sin(w*t-phi)
# check ODE L I' + R I = Bh S w sin(wt)
print('ode check',sp.simplify(sp.expand_trig(L*sp.diff(I,t)+R*I-Bh*S*w*sp.sin(w*t))))
T=2*sp.pi/w
Bx=sp.simplify(w/(2*sp.pi)*sp.integrate(mu*I/(2*a)*sp.cos(w*t),(t,0,T)))
By=sp.simplify(w/(2*sp.pi)*sp.integrate(mu*I/(2*a)*sp.sin(w*t),(t,0,T)))
print('Bx=',sp.simplify(Bx),' By=',sp.simplify(By))
k=sp.symbols('k',positive=True)  # k=mu0 pi a/(4L)
x=sp.symbols('x',positive=True)  # x=wL/R
Bx_k=sp.simplify((Bx/Bh).subs(mu,4*L*k/(sp.pi*a)).subs(w,x*R/L)); By_k=sp.simplify((By/Bh).subs(mu,4*L*k/(sp.pi*a)).subs(w,x*R/L))
print('Bx/Bh=',sp.factor(Bx_k),' By/Bh=',sp.factor(By_k))
tan=sp.simplify(By_k/(1+Bx_k)); print('tan theta=',sp.factor(tan))
xs=sp.solve(sp.diff(tan,x),x); print('x*=',xs,' tanmax=',[sp.simplify(tan.subs(x,s)) for s in xs])
print('limit x->oo: Bx/Bh',sp.limit(Bx_k,x,sp.oo),' By',sp.limit(By_k,x,sp.oo))
print('L->0 tan:',sp.simplify(sp.limit((By/(Bh+Bx)),L,0)))
# numeric ODE check with values
av,Rv,Lv,wv,Bhv,muv=0.10,2.0e-4,6.0e-7,2*np.pi*50,3.0e-5,4e-7*np.pi
f=lambda tt,y:[(Bhv*np.pi*av**2*wv*np.sin(wv*tt)-Rv*y[0])/Lv]
Tp=2*np.pi/wv; so=solve_ivp(f,[0,60*Tp],[0.0],max_step=Tp/400,rtol=1e-10,atol=1e-14,dense_output=True)
tt=np.linspace(50*Tp,60*Tp,200001); Ii=so.sol(tt)[0]
bx=np.mean(muv*Ii/(2*av)*np.cos(wv*tt)); by=np.mean(muv*Ii/(2*av)*np.sin(wv*tt))
kv=muv*np.pi*av/(4*Lv); xv=wv*Lv/Rv
print('num bx/Bh',bx/Bhv,' formula',-kv*xv**2/(1+xv**2),' by/Bh',by/Bhv,' formula',kv*xv/(1+xv**2))
# P176-original-like numbers for sanity of (1): tan2deg
print('R for 2deg (orig-like)', muv*np.pi*0.1*(2*np.pi*10)/(4*np.tan(np.radians(2))))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{a:.83,R:1.4,L:2.2,w:1.7,Bh:.62,mu:1.9,t:.47,k:.37,x:1.6}, {a:1.6,R:.55,L:.9,w:2.3,Bh:1.3,mu:.8,t:.21,k:.71,x:.45}]
_av=lambda f: sp.simplify(sp.integrate(sp.expand(f),(t,0,T))/T)
_Ph=S*(Bh*sp.cos(w*t)+0*sp.sin(w*t))                       # n=(cos ωt, sin ωt)（北, 西）、地磁気=(Bh, 0)
_I1=-sp.diff(_Ph,t)/R                                       # L=0：R I = -dΦ/dt
_N1=_av(mu*_I1/(2*a)*sp.cos(w*t)); _W1=_av(mu*_I1/(2*a)*sp.sin(w*t))
check(__file__, [('1','Φ',_Ph), ('1','I',_I1), ('1','北向き成分',_N1), ('1','西向き成分',_W1), ('1','tanθ',_W1/(Bh+_N1)),
                 ('2','北向き成分',Bx_k*Bh), ('2','西向き成分',By_k*Bh)], vals=_vals)
_y=sp.symbols('_y',positive=True); _k01={k:1/(1+_y)}          # 0<k<1 を _y>0 で表して、最大になる x を求める
_xm=[_s for _s in sp.solve(sp.numer(sp.together(sp.diff(tan.subs(_k01),x))),x)]; assert len(_xm)==1
_xm=_xm[0].subs(_y,1/k-1)
_tex=[('tan',tan,k*x/(1+(1-k)*x**2)), ('3 omega',_xm*R/L,R/(L*sp.sqrt(1-k))), ('3 tan',tan.subs(x,_xm),k/(2*sp.sqrt(1-k))),
      ('4 mag',1+sp.limit(Bx_k,x,sp.oo),1-k), ('4 west',sp.limit(By_k,x,sp.oo),0)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _s in _vals: assert all(float(tan.subs(x,_c*_xm).subs(_s))<float(tan.subs(x,_xm).subs(_s)) for _c in (.9,1.1))
_n={k:kv,x:xv}; assert _ok(bx/Bhv,Bx_k.subs(_n),2e-5) and _ok(by/Bhv,By_k.subs(_n),2e-5)      # 微分方程式の数値積分
