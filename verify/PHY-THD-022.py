# T20223-1: semipermeable membrane; Y = heat ballast; effective exponent; membrane rupture
import sympy as sp
n,nu,R,T,T0,V,V0,M,g,S,dh,dT,dV=sp.symbols('n nu R T T0 V V0 M g S dh dT dV',positive=True)
P=M*g/S
# (1) X partial pressure equal on both sides; piston feels only X
Veq=sp.solve(sp.Eq(P*(V+V0),n*R*T0),V)[0]; print('V =',Veq)
print('bottom force =',sp.simplify(P*S+nu*n*R*T0/V0*S))
# (2) isobaric heating
dTsol=sp.solve(sp.Eq(P*S*dh,n*R*dT),dT)[0]
Q=sp.Rational(3,2)*(1+nu)*n*R*dTsol+P*S*dh
print('Q =',sp.factor(Q)); print('nu for Q=4Mg dh:',sp.solve(sp.Eq(Q,4*M*g*dh),nu))
# (3) adiabatic: (3/2)(1+nu) n R dT = - p dVx, p=nRT/Vx
Vx=sp.symbols('V_x',positive=True)
Tf=sp.Function('T')
ode=sp.Eq(sp.Rational(3,2)*(1+nu)*Tf(Vx).diff(Vx),-Tf(Vx)/Vx)
s=sp.dsolve(ode); print(s)
kappa=1+sp.Rational(2,3)/(1+nu); print('kappa=',sp.simplify(kappa))
print('T ratio when Vx halves:',sp.simplify(2**(sp.Rational(2,3)/(1+nu))),' nu=1 ->',2**sp.Rational(1,3))
# (4) rupture: energy U+Mgh conserved, final eq (1+nu)nRTf = P*Wf
Tf_,Wf,Wi=sp.symbols('T_f W_f W_i',positive=True)
sol=sp.solve([sp.Eq(sp.Rational(3,2)*(1+nu)*n*R*(Tf_-T0),-P*(Wf-Wi)),sp.Eq((1+nu)*n*R*Tf_,P*Wf)],[Tf_,Wf],dict=True)[0]
sol={k:sp.simplify(v.subs(Wi,n*R*T0/P)) for k,v in sol.items()}
print('T_f/T0 =',sp.factor(sol[Tf_]/T0),'  W_f/W_i =',sp.factor(sol[Wf]/(n*R*T0/P)))
print('nu=1:',sol[Tf_].subs(nu,1)/T0, sol[Wf].subs(nu,1)/(n*R*T0/P))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_D,_h=sp.symbols('Delta h',positive=True)                  # 採点器は Δh を Δ×h と読む
_bot=(n*R*T0/(Veq+V0)+nu*n*R*T0/V0)*S                     # 底面：X と Y の分圧の和×面積
_TV=s.rhs; _pV=n*R*_TV/Vx                                 # 断熱変化の微分方程式の解
_kap=sp.simplify(-Vx*sp.diff(_pV,Vx)/_pV); _r=sp.simplify(_TV.subs(Vx,Vx/2)/_TV)
assert Vx not in _kap.free_symbols                       # pV^κ が一定（κ は体積によらない）
_xr=sp.simplify(sol[Wf]/(n*R*T0/P))
check(__file__, [('1','V',Veq), ('1','底面が受ける力',_bot), ('2','Q',Q.subs(dh,_D*_h)), ('2','ν',sp.solve(sp.Eq(Q,4*M*g*dh),nu)[0]),
                 ('3','κ',_kap), ('3','温度',_r*T0), ('4','T_f',sol[Tf_]), ('4','体積の倍率',_xr),
                 ('4','ν=1 のときの T_f',sol[Tf_].subs(nu,1)), ('4','ν=1 のときの体積の倍率',_xr.subs(nu,1))],
      vals=[{n:.31,R:8.31,T0:307.,S:.021,M:13.,g:9.8,V0:.0043,nu:.7,_D:.01,_h:3.7},{n:1.7,R:8.31,T0:411.,S:.034,M:41.,g:9.8,V0:.027,nu:2.3,_D:.02,_h:1.9}])
