# Q115-1: can a balloon filled from a high-pressure tank lift the tank?
import sympy as sp
p,pa,V0,sig,rw,Ma,Mh,Rg,T,r,t=sp.symbols('p p_a V0 sigma rho_w M_a M_h R T r t',positive=True)
# (1) thin spherical shell: p*pi r^2 = sigma*2 pi r t -> t
tt=sp.solve(sp.Eq(p*sp.pi*r**2,sig*2*sp.pi*r*t),t)[0]
mw=4*sp.pi*r**2*tt*rw; V=sp.Rational(4,3)*sp.pi*r**3
print('wall mass / (p V rho_w/sigma)=',sp.simplify(mw/(p*V*rw/sig)))
# cylinder (long, ignore end caps): hoop stress p r = sigma t
Lc=sp.symbols('L',positive=True)
tc=p*r/sig; mc=2*sp.pi*r*Lc*tc*rw; Vc=sp.pi*r**2*Lc
print('cyl wall mass/(pV rho_w/sigma)=',sp.simplify(mc/(p*Vc*rw/sig)))
# (2) balloon volume after isothermal transfer: (p-pa)V0 = pa Vb
Vb=(p-pa)*V0/pa
rho_a=pa*Ma/(Rg*T); rho_h=pa*Mh/(Rg*T)
lift=(rho_a-rho_h)*Vb
cond=sp.simplify(lift-sp.Rational(3,2)*p*V0*rw/sig)
S=sig/rw
Smin=sp.Rational(3,2)*Rg*T/(Ma-Mh)
print('Smin',Smin)
x=sp.symbols('x',positive=True)
# lift >= mw  <=> (Ma-Mh)/(RT) (x-1) >= 3/2 x /S
xs=sp.solve(sp.Eq((Ma-Mh)/(Rg*T)*(x-1),sp.Rational(3,2)*x*rw/sig),x)[0]
print('x_min',sp.simplify(xs), ' = S/(S-Smin)?',sp.simplify(xs-S/(S-Smin)))
# 参考（材料の数値例，問題文には含まない）
vals={Rg:8.3,T:300,Ma:29e-3,Mh:2.0e-3}
Sm=float(Smin.subs(vals)); print('Smin num',Sm)
steel=5.0e8/7.9e3; cf=1.5e9/1.6e3
print('steel S',steel,' CFRP S',cf)
print('CFRP min pressure ratio',cf/(cf-Sm))
# check for x=200 with CFRP: lift/mass
xv=200
print('CFRP x=200 lift/mass', ( (29e-3-2e-3)/(8.3*300)*(xv-1) )/(1.5*xv/cf))
print('steel x->inf lift/mass', ( (29e-3-2e-3)/(8.3*300) )/(1.5/steel))
# ---- 新しい (3)：円筒形での限界 S_min'，V0 と T への依存
mcyl_expr=2*p*V0*rw/sig
assert sp.simplify(mc/Vc*V0-mcyl_expr)==0
# 条件 lift >= m_cyl を S について x→∞ で
Scyl_cond=sp.solve(sp.Eq((Ma-Mh)/(Rg*T),2/S),sig)[0]/rw
Smin_c=sp.simplify(Scyl_cond); print("(3a) S_min' =",Smin_c,' 比',sp.simplify(Smin_c/Smin))
assert sp.simplify(Smin_c-2*Rg*T/(Ma-Mh))==0 and sp.simplify(Smin_c/Smin)==sp.Rational(4,3)
# 有限の x でも円筒の方が厳しい：x_min' = S/(S - S_min') > S/(S - S_min)
xs_c=sp.solve(sp.Eq((Ma-Mh)/(Rg*T)*(x-1),2*x*rw/sig),x)[0]
assert sp.simplify(xs_c-S/(S-Smin_c))==0
# (3b) 持ち上げる力と壁の重さはともに V0 に比例（比は V0 によらない），持ち上げる力 ∝ 1/T
ratio=sp.simplify(lift/(sp.Rational(3,2)*p*V0*rw/sig))
assert sp.diff(ratio,V0)==0
assert sp.simplify(sp.diff(lift*T,T))==0 and sp.diff(sp.Rational(3,2)*p*V0*rw/sig,T)==0
assert sp.simplify(sp.diff(Smin/T,T))==0
print('(3b) lift/壁の重さ は V0 によらない；lift∝1/T，壁の重さは T によらない；S_min∝T')
print('OK (3)')
# (1)(2) 数値：外側が真空でも耐える最小の厚さの球殻で，持ち上げる力と壁の重さを直接比べる
import numpy as np
Rg_,T_,Ma_,Mh_,pa_,rw_,r_=8.3,300.,29e-3,2e-3,1.0e5,1.6e3,0.5
Sm_=3*Rg_*T_/(2*(Ma_-Mh_)); V0_=4/3*np.pi*r_**3
def margin(S_,x_):
    p_=x_*pa_; t_=p_*r_/(2*S_*rw_); return (Ma_-Mh_)/(Rg_*T_)*(p_-pa_)*V0_-4*np.pi*r_**2*t_*rw_
for k_ in (0.8,1.0):                       # S<=S_min では有限の圧力で持ち上がらない
    assert all(margin(k_*Sm_,x_)<0 for x_ in np.logspace(0.01,8,300))
for k_ in (1.2,2.0,5.0):                   # S>S_min では x=S/(S-S_min) が境目
    xc=k_/(k_-1); assert margin(k_*Sm_,xc*0.999)<0<margin(k_*Sm_,xc*1.001)
print('OK (1)(2) 数値')
