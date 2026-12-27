import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,V,L,J=sp.symbols('m V L J',positive=True)
M=2*m
t0=sp.sqrt(3)*L/V; B=sp.Matrix([L,V*t0]); print('B at taut',B.T,'dist',sp.sqrt(B.dot(B)))
e=B/sp.sqrt(B.dot(B))
vA=sp.Matrix([0,0])+J*e/m; vB=sp.Matrix([0,V])-J*e/M
Jsol=sp.solve(sp.Eq((vB-vA).dot(e),0),J)[0]
vA=sp.simplify(vA.subs(J,Jsol)); vB=sp.simplify(vB.subs(J,Jsol))
print('vA',vA.T,'vB',vB.T)
K0=M*V**2/2; K1=(m*vA.dot(vA)+M*vB.dot(vB))/2
print('loss',sp.simplify(K0-K1))
vrel=vB-vA; vt=sp.sqrt(vrel.dot(vrel)); mu=m*M/(m+M)
print('T',sp.simplify(mu*vt**2/(2*L)),'omega',sp.simplify(vt/(2*L)))
# numeric: stiff string after t0 (rigid rod model as string remains taut: check tension>0)
mv,Vv,Lv=1.0,1.0,1.0
k=2e5
def rhs(t,s):
    xa,ya,xb,yb,uxa,uya,uxb,uyb=s
    d=np.array([xb-xa,yb-ya]); r=np.linalg.norm(d)
    f=k*max(r-2*Lv,0)*d/r
    return [uxa,uya,uxb,uyb,f[0]/mv,f[1]/mv,-f[0]/(2*mv),-f[1]/(2*mv)]
vAn=np.array([float(x) for x in vA.subs({m:1,V:1,L:1})]); vBn=np.array([float(x) for x in vB.subs({m:1,V:1,L:1})])
s0=[0,0,1,np.sqrt(3),*vAn,*vBn]
Tend=8*np.pi
sol=solve_ivp(rhs,[0,Tend],s0,rtol=1e-10,atol=1e-12,max_step=1e-3,dense_output=True)
ts=np.linspace(0,Tend,200001); S=sol.sol(ts)
sp_A=np.hypot(S[4],S[5]); sp_B=np.hypot(S[6],S[7])
print('A speed min/max',sp_A.min(),sp_A.max(),' B',sp_B.min(),sp_B.max())
print('first max of A at t-t0 =',ts[np.argmax(sp_A[:len(ts)//2+1])],'pred',8*np.pi/3)
print('first min of A at t-t0 =',ts[np.argmin(sp_A)],'pred',20*np.pi/3)
r=np.hypot(S[2]-S[0],S[3]-S[1]); print('string length range',r.min(),r.max())

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_G=(m*vA+M*vB)/(m+M); _r=vA-_G                       # 重心の速度と、重心から見た A の速度
_g=sp.simplify(sp.sqrt(_G.dot(_G))); _q=sp.simplify(sp.sqrt(_r.dot(_r)))
_om=(e[0]*vrel[1]-e[1]*vrel[0])/(2*L)                 # 反時計回りを正とする角速度
assert _om.subs({V:1,L:1})>0
_ang=lambda z: sp.atan2(sp.simplify(z[1]/V),sp.simplify(z[0]/V))
_tm=sp.Mod(_ang(_G)-_ang(_r),2*sp.pi)/_om
_t=[q for q in sp.solve(sp.Eq(L**2+(V*J)**2,(2*L)**2),J)][0]     # 糸の長さが 2L になる時刻
check(__file__, [('1','t_0',_t), ('1','B の位置',[L,V*_t]), ('2','A の速度',list(vA)), ('2','B の速度',list(vB)), ('3',1,K0-K1),
                 ('4','張力',mu*vt**2/(2*L)), ('5','最大値',_g+_q), ('5','最小値',_g-_q), ('5','時間',_tm)],
      vals=[{m:1.7,V:2.3,L:.6}, {m:.45,V:3.1,L:1.9}])
_n={m:mv,V:Vv,L:Lv}
assert _ok(sp_A.max(),(_g+_q).subs(_n),1e-3) and _ok(sp_A.min(),(_g-_q).subs(_n),1e-3)
assert _ok(ts[np.argmax(sp_A[:len(ts)//2+1])],_tm.subs(_n),5e-3) and abs(r-2*Lv).max()<1e-4
