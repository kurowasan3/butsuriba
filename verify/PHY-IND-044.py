# S0515-1 verification: MHD generator driven by constant pressure difference with wall drag kv
import sympy as sp
dp,w,d,l,B,k,rho,R,I,v,Eb=sp.symbols('Delta_p w d ell B k rho R I v E_b',positive=True)
r=rho*d/(l*w)
# (1) open circuit
v0=dp*w*d/k; V0=v0*B*d; print('v0=',v0,' V0=',sp.simplify(V0))
# (2) with R: unknowns v, I
sol=sp.solve([sp.Eq(dp*w*d, k*v+I*B*d), sp.Eq(v*B*d, I*(R+r))],[v,I],dict=True)[0]
print('v=',sp.simplify(sol[v]),'\nI=',sp.simplify(sol[I]))
V=sp.simplify(R*sol[I])
eps0=V0; rp=r+B**2*d**2/k
print('check V = eps0 - r\' I :',sp.simplify(V-(eps0-rp*sol[I])))
# (3) maximise P = R I^2
P=sp.simplify(R*sol[I]**2)
Rs=sp.solve(sp.diff(P,R),R); print('R*=',Rs)
Rst=Rs[0]; print('R*-r\' =',sp.simplify(Rst-rp))
Pmax=sp.simplify(P.subs(R,Rst)); print('Pmax=',Pmax,' check eps0^2/(4r\')',sp.simplify(Pmax-eps0**2/(4*rp)))
# (4) efficiency at R*
Pin=dp*w*d*sol[v].subs(R,Rst)
eta=sp.simplify(Pmax/Pin); print('eta=',eta, ' expected a/(2(2r+a)):',sp.simplify(eta-(B**2*d**2/k)/(2*(2*r+B**2*d**2/k))))
# energy balance
Ib=sol[I]; vb=sol[v]
print('power balance:',sp.simplify(dp*w*d*vb-(R+r)*Ib**2-k*vb**2))
# (5) pump: dp=0, battery Eb opposing generator EMF (upper electrode +)
Ir=sp.Symbol('I_r',real=True); vr=sp.Symbol('v_r',real=True)
s5=sp.solve([sp.Eq(0, k*vr+Ir*B*d), sp.Eq(vr*B*d-Eb, Ir*r)],[vr,Ir],dict=True)
print('pump:',s5)
vp=Eb*B*d/(B**2*d**2+k*r)
print('check vp:',sp.simplify(s5[0][vr]-vp) if s5 else None)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_D,_p,_z=sp.symbols('Delta p _z',positive=True)               # 採点器は Δp を Δ×p と読むので、同じ値になるように渡す
_d={dp:_D*_p}
_vals=[{_D:1.3,_p:.9,w:.7,d:.45,l:1.6,'l':1.6,B:1.9,k:.8,rho:2.1,R:.6,Eb:1.7}, {_D:.6,_p:2.7,w:1.4,d:.8,l:.9,'l':.9,B:.75,k:1.9,rho:.5,R:2.3,Eb:.4}]
_r=sp.integrate(rho/(l*w),(_z,0,d))                          # 厚さ dz の抵抗を直列に足す
_u0=sp.solve(sp.Eq(dp*w*d,k*v),v)[0]; _V0=sp.limit(V,R,sp.oo)   # 電流 0 の力のつり合い／つなぐ抵抗を限りなく大きくした電位差
check(__file__, [('1','u_0',_u0.subs(_d)), ('1','V_0',_V0.subs(_d)), ('1','r',_r)], vals=_vals)
_Q=B**2*d**2; _dn=_Q+k*(R+_r)
_tex=[('2 u',sol[v],dp*w*d*(R+_r)/_dn), ('2 I',sol[I],dp*w*B*d**2/_dn), ("2 r'",(_V0-V)/sol[I],_r+_Q/k), ('3 R',Rst,_r+_Q/k),
      ('3 Pmax',Pmax,dp**2*w**2*B**2*d**4/(4*k*(k*_r+_Q))), ('4 eta',eta,_Q/(2*(_Q+2*k*_r))), ('5 u',s5[0][vr],Eb*B*d/(_Q+k*_r))]
_tex=[(_n,_c.subs(_d),_f.subs(_d)) for _n,_c,_f in _tex]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _s in _vals: assert all(float(P.subs(R,_c*Rst).subs(_d).subs(_s))<float(Pmax.subs(_d).subs(_s)) for _c in (.9,1.1))
