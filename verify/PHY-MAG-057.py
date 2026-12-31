# パルス磁石：有限長ソレノイドの中心磁場（円電流の和），断熱発熱，L と R の計算，RL 回路の数値積分で Q/U を確かめる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp, quad
mu0,I,a,j,rho,D,c,tau,r0,l,Dl,Tt=sp.symbols('mu_0 I a j rho D c tau r_0 l Delta T',positive=True)
dT=Dl*Tt   # 採点器は ΔT を Δ と T の積として読む
# (1) 長さ l=2000a・半径 r0=50a の有限ソレノイドの中心の磁場を円電流の和で求め，l→∞ の値 μ0 I/a と比べる
def Bcenter(I_,a_,r_,L_):
    zs=(np.arange(int(L_/a_))+0.5)*a_-L_/2
    return sum(mu0_*I_*r_**2/(2*(r_**2+z*z)**1.5) for z in zs)
mu0_=1.0; Bn=Bcenter(1.0,1.0,50.0,20000.0); assert abs(Bn-1.0)<3e-3   # μ0 I/a=1
B=mu0*I/a; Bj=B.subs(I,j*a**2)
# (2) 体積 a^2Λ の導線の発熱 I^2 (ρΛ/a^2) τ ＝ 熱容量 D a^2 Λ c × 温度上昇
Lam=sp.symbols('Lambda',positive=True)
rise=sp.solve(sp.Eq((j*a**2)**2*rho*Lam/a**2*tau,D*a**2*Lam*c*sp.Symbol('x')),sp.Symbol('x'))[0]
jmax=sp.solve(sp.Eq(rise,dT),j)[0]; Bmax=Bj.subs(j,jmax)
# (3) 数値
num={a:2.0e-3,rho:2.0e-8,D:9.0e3,c:4.0e2,Dl:1,Tt:250,tau:2.0e-2,mu0:4*sp.pi*1e-7}
B3=float(Bmax.subs(num)); I3=float((jmax*a**2).subs(num)); print('Bmax=',B3,'I=',I3)
# (4) L：N=l/a 巻き，断面 π r0^2．R：導線の長さ N·2π r0，断面 a^2
N=l/a; L=mu0*N**2*sp.pi*r0**2/l; R=rho*N*2*sp.pi*r0/a**2; tL=sp.simplify(L/R)
tL4=float(tL.subs(num).subs(r0,1.0e-2)); print('tauL=',tL4)
# (5) 一定電流でのジュール熱と磁場のエネルギーの比
QU=sp.simplify(I**2*R*tau/(L*I**2/2)); QU5=float(QU.subs(num).subs(r0,1.0e-2))
# 参考：電圧 V=IR を τ だけ加える RL 回路を数値積分すると，τ≫τL で Q/U は 2τ/τL-3 に近づく（立ち上がりの遅れの分）
Ln,Rn=1.0,1.0/tL4; so=solve_ivp(lambda t,y:[(Rn*1.0-Rn*y[0])/Ln,Rn*y[0]**2],[0,2.0e-2],[0,0],rtol=1e-10,atol=1e-14)
Qn=so.y[1,-1]; Un=0.5*Ln*so.y[0,-1]**2; print('RL 回路の Q/U =',Qn/Un,' 2τ/τL =',QU5); assert abs(Qn/Un-(QU5-3))<1e-3
vals=[{mu0:1.3,I:2.1,a:0.4,j:3.3,rho:0.7,D:2.5,c:1.9,Dl:1.3,Tt:0.6,tau:0.8,r0:1.7,l:5.0}]
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
tl=sp.Symbol('tau_L',positive=True)
check(__file__,[('1','B',B),('1','jで表したB',Bj),('2','温度上昇',rise),('2','B_max',Bmax),('3','B_max',B3),('3','I',I3),('4','τ_L',tL),('4','τ_Lの値',tL4),
  ('5','Q/U',2*tau/tl),('5','Q/Uの値',QU5)],vals=[{**vals[0],tl:float(tL.subs(vals[0]))}],tol=1e-2)  # 数値の欄は有効数字2桁に丸めてある
assert abs(float(QU.subs(vals[0]))-float((2*tau/tl).subs({tau:vals[0][tau],tl:float(tL.subs(vals[0]))})))<1e-12
