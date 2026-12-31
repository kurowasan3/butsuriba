# 改題（2026-12-30）：動ける台車の上のばね振動（換算質量）
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,M,k,a,l,T0s,Ts=sp.symbols('m M k a l T_0 T',positive=True)
def run(mv,Mv,kv,av,tmax=20):
    f=lambda t,y:[y[2],y[3],-kv*(y[0]-y[1])/mv,kv*(y[0]-y[1])/Mv]   # X = xP - xQ
    return solve_ivp(f,[0,tmax],[-av,0,0,0],rtol=1e-11,atol=1e-13,max_step=1e-3,dense_output=True)
mv,Mv,kv,av=0.5,1.7,12.0,0.08
s=run(mv,Mv,kv,av); X=s.y[0]-s.y[1]
# 周期：X の極小の間隔
i=[j for j in range(1,len(X)-1) if X[j]<X[j-1] and X[j]<=X[j+1]]
Tn=s.t[i[2]]-s.t[i[1]]
Tsym=2*sp.pi*sp.sqrt(m*M/((M+m)*k)); NN={m:mv,M:Mv,k:kv,a:av}
assert abs(Tn-float(Tsym.subs(NN)))<2e-3
Vmax=np.abs(s.y[3]).max(); Qamp=(s.y[1].max()-s.y[1].min())/2
VmaxS=sp.sqrt(k*m/(M*(M+m)))*a; QampS=m*a/(M+m)
assert abs(Vmax-float(VmaxS.subs(NN)))<1e-5 and abs(Qamp-float(QampS.subs(NN)))<1e-6
assert np.allclose(mv*s.y[2]+Mv*s.y[3],0,atol=1e-9)
# (5) ばね上の点：壁端から割合 sfrac の点の位置が一定か
lv=0.3; sfrac=float((m/(M+m)).subs(NN)); p=s.y[1]+sfrac*(s.y[0]-s.y[1]+lv)
assert np.ptp(p)<1e-8
# (4)
Msym=sp.solve(sp.Eq(Ts**2/T0s**2,(Tsym/(2*sp.pi*sp.sqrt(m/k)))**2),M)[0]
T0v=float(2*sp.pi*np.sqrt(mv/kv)); Tv=float(Tsym.subs(NN))
assert abs(float(Msym.subs({m:mv,T0s:T0v,Ts:Tv}))-Mv)<1e-9
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{m:0.5,M:1.7,k:12.0,a:0.08,l:0.3,T0s:1.3,Ts:0.9},{m:2.1,M:0.6,k:3.0,a:0.2,l:0.5,T0s:2.0,Ts:0.7}]
check(__file__,[('1','T_0',2*sp.pi*sp.sqrt(m/k)),('1','最大の速さ',a*sp.sqrt(k/m)),('2','(a) V/v',-m/M),('2','(b) T',Tsym),
  ('3','速さの最大値',VmaxS),('3','振幅',QampS),('4','M',Msym),('5','距離',sp.Rational(1,1)*l*m/(M+m)),('5','ばね定数',k/(1-m/(M+m)))],vals=vals)
