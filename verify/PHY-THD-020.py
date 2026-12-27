# T20093-1: piston on coexisting liquid+vapor. Check (a) energy balance -> C dT = q dn_cond
# (b) small-oscillation period under adiabatic condition by direct ODE integration.
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
# symbolic first-order check
C,q,p,dv,A,y,al,M=sp.symbols('C q p Delta_v A y alpha M',positive=True)
dT=sp.symbols('dT')
dn_v=-A*y/dv           # vapor mol change when piston pushed down by y
uL=q-p*dv               # internal energy of vaporization per mol
sol=sp.solve(sp.Eq(C*dT+dn_v*uL, p*A*y),dT)[0]
print('dT =',sp.simplify(sol))
k=sp.simplify(A*al*sol/y); print('k_eff =',k, ' period=',sp.simplify(2*sp.pi*sp.sqrt(M/k)))
# isothermal heat out
print('Q_out(isothermal)=',sp.simplify(-(dn_v*uL - p*A*y)))
# numeric ODE
Cn,qn,p0,al_n,A_n,vg,vl,M_n,g=500.0,4.4e4,4.2e3,250.0,1e-2,0.6,1.8e-5,None,9.8
M_n=p0*A_n/g; dvn=vg-vl; uLn=qn-p0*dvn; T0=303.0
def rhs(t,s):
    z,zd,T=s  # z: piston height displacement (up +)
    pr=p0+al_n*(T-T0)
    zdd=(pr*A_n-M_n*g)/M_n
    dV=A_n*zd; dn=dV/dvn
    dTdt=-(uLn+pr*dvn)*dn/Cn
    return [zd,zdd,dTdt]
z0=-1e-4
T_init=T0+qn*A_n*(-z0)/(Cn*dvn)
s=solve_ivp(rhs,[0,200],[z0,0,T_init],max_step=0.01,rtol=1e-10,atol=1e-14)
z=s.y[0]; t=s.t
cross=[t[i] for i in range(1,len(t)) if z[i-1]<0<=z[i]]
Tnum=np.mean(np.diff(cross))
Tform=2*np.pi*np.sqrt(M_n*Cn*dvn/(al_n*qn*A_n**2))
print('period numeric',Tnum,'formula',Tform)

# 登録した答えとの照合
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_v=[{C:510.,q:4.1e4,p:4.3e3,dv:.63,A:.012,y:3.1e-3,al:260.,M:5.7},{C:83.,q:2.9e4,p:9.1e3,dv:.21,A:.034,y:1.7e-3,al:710.,M:23.}]
_Q=p*A*y-dn_v*uL                    # 等温：(された仕事)－(内部エネルギーの増加)＝熱浴へ移った熱
_vn=[{C:Cn,q:qn,p:p0,dv:dvn,A:A_n,al:al_n,M:M_n}]
_tex=[('2 Q',_Q,q*A*y/dv,_v), ('3 Δn',-dn_v,A*y/dv,_v), ('3 ΔT',sol,q*A*y/(C*dv),_v),
      ('4 τ',2*sp.pi*sp.sqrt(M/k),2*sp.pi*sp.sqrt(M*C*dv/(al*q*A**2)),_v)]
for _n,_c,_f,_vs in _tex:                # 名前、計算、答え、値の組
    for _s in _vs: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
assert _ok(Tnum,_tex[3][2].subs(_vn[0]),1e-3), '4 τ 数値積分'
assert float(sol.subs(_v[0]))>0 and float(k.subs(_v[0]))>0     # 断熱では温度が上がり、押し下げると押し戻される
# (1) 等温：温度が T0 のままなら圧力も p0 のまま。ピストンは押し下げた位置から動かない
_iso=solve_ivp(lambda t,s:[s[1],((p0+al_n*(T0-T0))*A_n-M_n*g)/M_n],[0,50],[-1e-3,0],rtol=1e-10,atol=1e-14)
assert np.max(np.abs(_iso.y[0]+1e-3))<1e-9 and np.max(np.abs(_iso.y[1]))<1e-9, '1 静止'
print('PHY-THD-020：答えの式',len(_tex),'個と一致')
