# K20022-1 verification: rod on V-shaped rails in 1/x field, rod resistance per length lambda
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
mu,I,k,lam,m,v0,x0,x,x1=sp.symbols('mu0 I k lambda m v0 x0 x x1',positive=True)
B=mu*I/(2*sp.pi*x)
Phi=sp.integrate(B*k*sp.Symbol('s'),(sp.Symbol('s'),x1,x)) if False else sp.integrate((mu*I/(2*sp.pi*sp.Symbol('s')))*k*sp.Symbol('s'),(sp.Symbol('s'),x1,x))
print('flux:',sp.simplify(Phi),' dPhi/dx:',sp.simplify(sp.diff(Phi,x)))
K0=mu*I*k/(2*sp.pi); G=K0**2/(lam*k)
xf=x0*sp.exp(m*v0/G); print('x_f =',sp.simplify(xf))
print('Q =',sp.simplify(K0/(lam*k)*sp.log(xf/x0)),' m v0/K0 =',sp.simplify(m*v0/K0))
print('x at v0/2:',sp.simplify(x0*sp.exp(m*v0/(2*G))))
# numeric ODE
vals={mu:4e-7*np.pi,I:2*np.pi/(4e-7*np.pi)/0.5*0.3,k:0.5,lam:0.4,m:0.05,v0:2.0,x0:0.1}  # dimensionless-ish: K0=0.3
K0n=float(K0.subs(vals)); Gn=float(G.subs(vals)); mn=0.05
def rhs(t,y):
    X,V,Q,H=y
    i=K0n*V/(vals[lam]*vals[k]*X)
    return [V,-i*K0n/mn,i,i*i*vals[lam]*vals[k]*X]
sol=solve_ivp(rhs,[0,2000],[0.1,2.0,0,0],rtol=1e-10,atol=1e-14)
Xe,Ve,Qe,He=sol.y[:,-1]
print('Gamma=',Gn,' num x_end',Xe,' formula xf',float(xf.subs(vals)),' v_end',Ve)
print('num Q',Qe,' formula',float((m*v0/K0).subs(vals)),' heat',He,' 1/2mv0^2',0.5*mn*4)
# check v(x) relation at an intermediate time
j=len(sol.t)//3; Xj,Vj=sol.y[0,j],sol.y[1,j]
print('v(x) check',Vj, 2.0-Gn/mn*np.log(Xj/0.1))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_v=sp.Symbol('v',positive=True)
_V=sp.diff(Phi,x)*_v; _i=_V/(lam*k*x); _F=_i*B*k*x                          # 起電力 dΦ/dt、レール間の抵抗 λkx、電磁力 iB(kx)
_vx=v0+sp.integrate(sp.expand(-_F/(m*_v)),(x,x0,x))                         # m v dv/dx=−F
_xf=sp.solve(sp.Eq(_vx,0),x)[0]; _xh=sp.solve(sp.Eq(_vx,v0/2),x)[0]
_Q=sp.integrate(sp.simplify(_i/_v),(x,x0,_xf))                              # ∫i dt=∫(i/v)dx
_vals=[{mu:1.7,I:2.9,k:.6,lam:.35,m:.21,_v:.8,v0:1.3,x0:.43,x:.51,x1:.17}, {mu:.9,I:3.7,k:1.3,lam:.22,m:.57,_v:1.1,v0:2.6,x0:.71,x:.93,x1:.38}]
for _s in _vals: _s['lam']=_s[lam]                                          # λ の名前を道具の読める形でも渡す
check(__file__, [('1','Φ',Phi), ('1','V',_V), ('2','i',_i), ('2','F',_F), ('3','v',_vx), ('3','x_f',_xf), ('4','Q',_Q)], vals=_vals)
# 記述の欄 (3)：速さが半分になる位置、(4)：力積 ∫iB(kx)dt=(μ0 I k/2π)Q が m v0 に等しい
_desc=[('v0/2 の位置',sp.sqrt(x0*_xf),_xh), ('力積',m*v0,sp.simplify(_F/_i)*_Q)]
for _nm,_ans,_got in _desc:
    for _s in _vals: assert _ok(sp.N(sp.sympify(_ans).subs(_s)),sp.N(sp.sympify(_got).subs(_s))), _nm
# 数値積分と比べる
_n=dict(vals); _h=sp.lambdify(x,_vx.subs(_n))
assert _ok(Xe,_xf.subs(_n)) and _ok(Qe,_Q.subs(_n)) and _ok(He,(m*v0**2/2).subs(_n))
assert all(abs(b_-_h(a_))<1e-6 for a_,b_ in zip(sol.y[0],sol.y[1]))
