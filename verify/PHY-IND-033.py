# J127-1 検証：一定速度で駆動される棒が自由な棒を引きずる過程のジュール熱（段階的・連続的な加速）
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp, quad
t,m,B,l,R,w,al,T=sp.symbols('t m B l R w alpha T',positive=True)
tau=2*m*R/(B**2*l**2)
v=sp.Function('v')
sol=sp.dsolve(sp.Eq(m*v(t).diff(t),B*l*B*l*(w-v(t))/(2*R)),v(t),ics={v(0):0}).rhs
print('(1) v(t)=',sp.simplify(sol))
I=B*l*(w-sol)/(2*R)
H=sp.integrate(2*R*I**2,(t,0,sp.oo)); print('(2) heat=',sp.simplify(H))
Wext=sp.integrate(B*l*I*w,(t,0,sp.oo)); print('    Wext=',sp.simplify(Wext))
dx=sp.integrate(w-sol,(t,0,sp.oo)); print('(3) lag=',sp.simplify(dx))
# (4) N段階
N=sp.symbols('N',positive=True,integer=True)
print('(4) N steps heat =',sp.simplify(N*sp.Rational(1,2)*m*(w/N)**2))
# (5) 一定加速度 alpha で 0->w（時間 T=w/alpha）
s=sp.Function('s')
ss=sp.dsolve(sp.Eq(s(t).diff(t),al-s(t)/tau),s(t),ics={s(0):0}).rhs
k=B**2*l**2/(2*R)
H5=sp.integrate(k*ss**2,(t,0,w/al))+k*(ss.subs(t,w/al))**2*tau/2
H5=sp.simplify(H5.subs(al,w/T))
target=m*w**2*(tau/T)*(1-(tau/T)*(1-sp.exp(-T/tau)))
print('(5) diff=',sp.simplify(H5-target))
print('   T->0:',sp.limit(target,T,0),'  T->oo leading:',sp.limit(target*T,T,sp.oo))
# 数値積分で (5) 照合
mn,Bn,ln,Rn,wn,Tn=0.1,0.5,0.4,0.2,2.0,1.5
taun=2*mn*Rn/(Bn**2*ln**2); kn=Bn**2*ln**2/(2*Rn)
uq=lambda tt: wn*min(tt/Tn,1.0)
def f(tt,y): 
    rel=uq(tt)-y[0]; return [kn*rel/mn, kn*rel**2]
r=solve_ivp(f,[0,Tn+40*taun],[0,0],rtol=1e-10,atol=1e-12,max_step=0.01)
print('num heat=',r.y[1,-1],' formula=',float(target.subs({m:mn,w:wn,T:Tn,B:Bn,l:ln,R:Rn})))
# (2) 数値
r2=solve_ivp(lambda tt,y:[kn*(wn-y[0])/mn,kn*(wn-y[0])**2,(wn-y[0])],[0,60*taun],[0,0,0],rtol=1e-10,atol=1e-12)
print('num heat2=',r2.y[1,-1],' 0.5mw^2=',0.5*mn*wn**2,' lag=',r2.y[2,-1],' formula',float(dx.subs({m:mn,w:wn,B:Bn,l:ln,R:Rn})))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_y=sp.Symbol('_y',positive=True); _z=sp.Function('z')
_k=B*l*(B*l/(2*R))                                                          # 相対速さ 1 あたりの電磁力
_tau=sp.simplify(m/_k)
_HN=N*H.subs(w,w/N)                                                         # 各段階は、相対速さ w/N から始まる (2) と同じ過程
_rel=sp.limit(sp.dsolve(sp.Eq(m*(al-_z(t).diff(t)),_k*_z(t)),_z(t),ics={_z(0):0}).rhs,t,sp.oo).subs(al,w/T)      # P の加速度 = α−(相対速さの変化)
_vals=[{m:.13,B:.57,l:.43,R:.29,w:1.7,T:310.,N:3,t:1.9}, {m:.41,B:1.3,l:.67,R:.83,w:2.9,T:570.,N:5,t:.62}]
for _s in _vals: _s['tau']=float(_tau.subs(_s))
check(__file__, [('2','H_1',H), ('2','W',Wext), ('4','H_2',_HN.subs(N,2)), ('4','H_N',_HN), ('5','相対速さ',_rel), ('5','H(T)',_k*_rel**2*T)], vals=_vals)
for _s in _vals: assert _ok(H5.subs(_s),(_k*_rel**2*T).subs(_s),.02)         # 近似しない積分 H5 とも、T≫τ で近い
# 記述の欄 (1)(3)
_ta=2*m*R/(B*l)**2
_desc=[('v(t)',w*(1-sp.exp(-t/_ta)),sol), ('間隔の広がり',w*_ta,dx)]
for _nm,_ans,_got in _desc:
    for _s in _vals: assert _ok(sp.N(sp.sympify(_ans).subs(_s)),sp.N(sp.sympify(_got).subs(_s))), _nm
# 数値積分と比べる
_n={m:mn,w:wn,T:Tn,B:Bn,l:ln,R:Rn}
assert _ok(r.y[1,-1],H5.subs(_n)) and _ok(r2.y[1,-1],H.subs(_n)) and _ok(r2.y[2,-1],dx.subs(_n))
