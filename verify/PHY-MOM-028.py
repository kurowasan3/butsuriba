import numpy as np
from scipy.integrate import solve_ivp
# D1: P1 (0,0) lower, Q1 (0,2a) upper, vel +x ; D2: Q2 (0,0) upper, P2 (0,-4a) lower, vel -x
a=1.0; v=1.0; m=1.0
kr=4e5; kc=4e6; rad=0.01
L1,L2=2*a,4*a
def rhs(t,s):
    p=s[:8].reshape(4,2); u=s[8:].reshape(4,2); F=np.zeros((4,2))
    for (i,j,L) in [(0,1,L1),(2,3,L2)]:
        dvec=p[j]-p[i]; dist=np.linalg.norm(dvec); f=kr*(dist-L)*dvec/dist
        F[i]+=f; F[j]-=f
    for i in (0,1):
        for j in (2,3):
            dvec=p[j]-p[i]; dist=np.linalg.norm(dvec)
            if dist<2*rad:
                f=kc*(2*rad-dist)*dvec/dist; F[j]+=f; F[i]-=f
    return np.concatenate([u.ravel(),(F/m).ravel()])
# start slightly before contact so that P1 and Q2 approach head on
x0=0.05
p0=np.array([[-x0-rad,0],[-x0-rad,2*a],[x0+rad,0],[x0+rad,-4*a]])
u0=np.array([[v,0],[v,0],[-v,0],[-v,0]])
s0=np.concatenate([p0.ravel(),u0.ravel()])
T=10.0
sol=solve_ivp(rhs,[0,T],s0,method='DOP853',rtol=1e-9,atol=1e-11,max_step=2e-3,dense_output=True)
ts=np.linspace(0,T,2001)
for tt in [0.02,0.2,1.0,3.0,6.0,6.4,7.0,9.0]:
    s=sol.sol(tt); u=s[8:].reshape(4,2)
    c1=(u[0]+u[1])/2; c2=(u[2]+u[3])/2
    print(f't={tt:5.2f} vcm1={np.linalg.norm(c1):.4f} vcm2={np.linalg.norm(c2):.4f}', np.round(u,3).tolist())
print('expected 2nd collision at t ~',0.05/1+2*np.pi*a/v)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
import sympy as sp
_a,_v,_m,_p,_q=sp.symbols('a v m p q',positive=True); _x,_y=sp.symbols('_x _y')
# 棒は y 方向なので撃力は P1,Q2 の間の x 方向だけ。運動量とエネルギーの保存（衝突前と同じ解は除く）
_s=[s for s in sp.solve([_x+_y, _x**2+_y**2-2*_v**2],[_x,_y],dict=True) if s[_x]!=_v][0]
_P1,_Q1,_Q2,_P2=_s[_x],_v,_s[_y],-_v
_w1=(_Q1-_P1)/(2*_a); _w2=(_Q2-_P2)/(4*_a)    # 上の球が右、下の球が左なら正（時計回り）
assert _P1+_Q1==0 and _Q2+_P2==0
# 小球が O に来るのは、D1 は半周 π/ω1 ごと、D2 は半周 π/ω2 ごと。初めて一致する時刻
_r=sp.nsimplify(_w1/_w2); _t2=_r.p*sp.pi/_w1
assert _r.p%2==0 and _r.q%2==1    # D1 は P1（偶数回目）、D2 は P2（奇数回目）
check(__file__, [('1',1,_P1), ('1',2,_Q1), ('1',3,_Q2), ('1',4,_P2), ('1',5,_w1), ('1',6,_w2), ('2','張力',_m*_a*_w1**2), ('3','時刻',_t2)],
      vals=[{_a:1.3,_v:2.7,_m:.6}, {_a:.45,_v:1.9,_m:3.1}])
# (5) 2b：半周の時間の比が b/a=p/q なので、D1 が p 回・D2 が q 回半周したとき
_wb=2*_v/(2*_a*_p/_q); assert sp.simplify(_p*sp.pi/_w1-_q*sp.pi/_wb)==0 and sp.simplify(_p*sp.pi/_w1-_p*sp.pi*_a/_v)==0
# 数値積分（かたいばねの棒）：衝突は t=0.05 ごろ。重心の速さは v → 0 → v
_c=lambda tt: [np.linalg.norm(q) for q in ((sol.sol(tt)[8:10]+sol.sol(tt)[10:12])/2,(sol.sol(tt)[12:14]+sol.sol(tt)[14:16])/2)]
for _t in (.02,9.): assert all(abs(q-v)<.02 for q in _c(_t))
for _t in (.2,1.,3.,6.): assert all(q<.02 for q in _c(_t))
_j=next(tt for tt in np.arange(1,T,1e-3) if _c(tt)[0]>v/2); assert _ok(_j-x0/v,_t2.subs({_a:a,_v:v}),5e-3)
_u=sol.sol(.05+1.)[8:].reshape(4,2)       # 1 だけ後：相対速度の大きさ/棒の長さ＝角速度
assert _ok(np.linalg.norm(_u[1]-_u[0])/L1,v/a,.02) and _ok(np.linalg.norm(_u[3]-_u[2])/L2,v/(2*a),.02)
_u=sol.sol(9.)[8:].reshape(4,2); assert np.allclose(_u,[[v,0],[v,0],[-v,0],[-v,0]],atol=.05)
