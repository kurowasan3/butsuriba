# T20222-1: coil cart with battery opposing ideal diode -> current only when BLv>V; energy split
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
# symbolic: exact identity dE_b = V I dt = -(V/BL) m dv  -> E_b = m u (v0-u); heat = KE loss - E_b
m,v0,u=sp.symbols('m v0 u',positive=True)
Eb=m*u*(v0-u); H=sp.Rational(1,2)*m*(v0**2-u**2)-Eb
print('heat =',sp.factor(H))
print('maximize Eb over u:',sp.solve(sp.diff(Eb,u),u),' Eb max=',sp.simplify(Eb.subs(u,v0/2)),' heat=',sp.simplify(H.subs(u,v0/2)))
# small-change per strip: impulse = BL*(BLv-V)/R * d/v
B,L,R,d,V,v=sp.symbols('B L R d V v',positive=True)
print('Delta v per strip =',sp.simplify(B*L*(B*L*v-V)/R*(d/v)/m))
# numeric: many strips, exact ODE (only front side conducts)
Bn,Ln,Rn,dn,mn,Vn,v0n=0.5,0.2,0.05,0.02,0.1,0.2,4.0   # u=V/(BL)=2.0
un=Vn/(Bn*Ln); gap=0.5   # strip period (>L)
def rhs(t,y):
    x,vv,Eb,Q=y
    xs=(x+Ln/2)%gap   # front side position relative to strip start
    I=0.0
    if xs<dn:
        I=max(Bn*Ln*vv-Vn,0)/Rn
    return [vv,-Bn*Ln*I/mn,Vn*I,I*I*Rn]
sol=solve_ivp(rhs,[0,400],[0,v0n,0,0],max_step=0.0005,rtol=1e-9,atol=1e-12)
vf,Ebf,Qf=sol.y[1,-1],sol.y[2,-1],sol.y[3,-1]
print('final v',vf,' u',un)
print('E_b num',Ebf,' formula m u (v0-v_f)',mn*un*(v0n-vf), ' limit m u(v0-u)',mn*un*(v0n-un))
print('heat num',Qf,' KEloss - Eb',0.5*mn*(v0n**2-vf**2)-mn*un*(v0n-vf),' limit',0.5*mn*(v0n-un)**2)
# check per-strip small change formula on first strip
k=Bn**2*Ln**2*dn/(mn*Rn); print('predicted first-strip dv',k*(1-un/v0n))
i=np.argmax(sol.y[0]>gap-Ln/2+dn+1e-3); print('numeric first-strip dv',v0n-sol.y[1,i])

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
# 運動方程式 m dv=−BLI dt、回路の式 RI=BLv−V から、電池 VI dt と抵抗 RI^2 dt を v の積分にする
_us=sp.solve(sp.Eq(B*L*v-V,0),v)[0]                               # 電流が流れなくなる速さ
_eb=sp.integrate(-V*m/(B*L),(v,v0,_us)); _hq=sp.integrate(-(B*L*v-V)*m/(B*L),(v,v0,_us))
_Vm=sp.solve(sp.diff(_eb,V),V)[0]; assert sp.diff(_eb,V,2).is_negative
_vals=[{m:.47,v0:4.3,B:.53,L:.37,V:.41,R:.71,d:.13,v:3.4}, {m:1.9,v0:2.7,B:1.3,L:.62,V:1.1,R:2.3,d:.29,v:2.1}]
for _s in _vals: _s[u]=float(_us.subs(_s))
check(__file__, [('3','E_b',_eb), ('3','Q',_hq), ('4','V',_Vm), ('4','E_b',_eb.subs(V,_Vm)), ('4','Q',_hq.subs(V,_Vm))], vals=_vals)
# 記述の欄 (1)(2)
_i=sp.Symbol('_i'); _i1=sp.solve(sp.Eq(B*L*v-V-R*_i,0),_i)[0]
_desc=[('電流',B*L*(v-u)/R,_i1), ('Δv',B**2*L**2*d/(m*R)*(v-u)/v,B*L*_i1*(d/v)/m)]
for _nm,_ans,_got in _desc:
    for _s in _vals: assert _ok(sp.N(sp.sympify(_ans).subs(_s)),sp.N(sp.sympify(_got).subs(_s))), _nm
# 数値積分（帯を1つずつ通る）と比べる
_n={m:mn,v0:v0n,B:Bn,L:Ln,V:Vn,R:Rn,d:dn,v:v0n}
assert _ok(vf,_us.subs(_n)) and _ok(Ebf,_eb.subs(_n)) and _ok(Qf,_hq.subs(_n)) and _ok(v0n-sol.y[1,i],_desc[1][2].subs(_n),.01)
