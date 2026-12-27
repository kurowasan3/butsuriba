# T20151-1: release of the pivot of a pendulum -> CM free fall + uniform rotation
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,M,l,g,v0,al=sp.symbols('m M l g v0 alpha',positive=True)
# (1) slack angle with B fixed
v2=v0**2-2*g*l*(1+sp.sin(al))
T=m*v2/l-m*g*sp.sin(al)
print('(1) sin alpha =',sp.solve(sp.Eq(T,0),sp.sin(al)))
u2=v0**2-2*g*l
T1=m*u2/l; mu=m*M/(m+M); T2=mu*u2/l
print('(2) T1,T2,ratio',T1,sp.simplify(T2),sp.simplify(T2/T1))
u=sp.sqrt(u2); t1=sp.pi*l/(2*u)
yB=m*u*t1/(m+M)-g*t1**2/2-m*l/(m+M)
print('(5) yB=',sp.simplify(sp.expand(yB)))
# numeric check with stiff spring
vals=dict(m=1.0,M=2.0,l=1.0,g=9.8); vv0=np.sqrt(3.5*9.8*1.0)
mm,MM,ll,gg=vals['m'],vals['M'],vals['l'],vals['g']
uu=np.sqrt(vv0**2-2*gg*ll)
K=2e7
def f(t,s):
    xa,ya,xb,yb,vxa,vya,vxb,vyb=s
    dx,dy=xa-xb,ya-yb; r=np.hypot(dx,dy); Ten=K*(r-ll)
    ex,ey=dx/r,dy/r
    return [vxa,vya,vxb,vyb,-Ten*ex/mm,-gg-Ten*ey/mm,Ten*ex/MM,-gg+Ten*ey/MM]
# static stretch for centripetal at t=0 to reduce ringing
Ttheory=mm*MM/(mm+MM)*uu**2/ll
s0=[ll+Ttheory/K,0,0,0,0,uu,0,0]
tt1=np.pi*ll/(2*uu)
sol=solve_ivp(f,[0,tt1],s0,rtol=1e-10,atol=1e-12,method='DOP853',dense_output=True)
xa,ya,xb,yb=sol.y[:4,-1]
print('num A rel B at t1 (should be ~(0,l)):',xa-xb,ya-yb)
yBth=float(yB.subs({m:mm,M:MM,l:ll,g:gg,v0:vv0}))
print('num yB',yb,' theory',yBth,' xB num',xb,' theory',mm*ll/(mm+MM))
ts=np.linspace(0,tt1,50); S=sol.sol(ts)
Tn=K*(np.hypot(S[0]-S[2],S[1]-S[3])-ll)
print('tension num mean/min/max',Tn.mean(),Tn.min(),Tn.max(),' theory',Ttheory)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_T,_t=sp.symbols('_T _t',positive=True)
_vals=[{m:.6,M:1.7,l:.83,g:9.8,v0:sp.sqrt(3.1*9.8*.83)}, {m:1.9,M:.7,l:1.4,g:9.8,v0:sp.sqrt(4.6*9.8*1.4)}]     # 2gl < v0^2 < 5gl
_u=sp.sqrt(v2.subs(al,0))                                    # 糸が水平なときの速さ（エネルギー保存）
_T2=sp.solve(sp.Eq(_T/m+_T/M,_u**2/l),_T)[0]                 # 相対運動の向心加速度 = 2球の加速度の差（水平方向は張力だけ）
_w=_u/l; _t1=sp.pi/2/_w                                      # 相対運動は一定の角速度で 1/4 回転
_xB=m*l/(m+M)-m/(m+M)*l*sp.cos(_w*_t)                        # 重心 ∓ 相対位置
_yB=m*_u/(m+M)*_t-g*_t**2/2-m/(m+M)*l*sp.sin(_w*_t)
check(__file__, [('1','sin(α)',sp.solve(sp.Eq(T,0),sp.sin(al))[0]), ('2','T_1',T.subs(al,0)), ('2','T_2',_T2), ('3','t_1',_t1), ('5','x_B',_xB.subs(_t,_t1))], vals=_vals)
_aB=sp.sqrt(sp.diff(_xB,_t,2)**2+sp.diff(_yB,_t,2)**2).subs(_t,0)       # B の位置の式を2回微分
_tex=[('4 aB',_aB,sp.sqrt(g**2+(m*(v0**2-2*g*l)/((m+M)*l))**2)),
      ('5 yB',_yB.subs(_t,_t1),m*l/(m+M)*(sp.pi/2-1)-sp.pi**2*g*l**2/(8*(v0**2-2*g*l)))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
_num={m:mm,M:MM,l:ll,g:gg,v0:vv0}                            # 数値積分（かたいばねで代用した糸）
assert _ok(tt1,_t1.subs(_num)) and abs(xa-xb)<1e-5 and _ok(ya-yb,ll,1e-5)                  # t1 で A が B の真上
assert _ok(xb,_xB.subs(_t,_t1).subs(_num),1e-5) and _ok(yb,_yB.subs(_t,_t1).subs(_num),1e-5)
assert Tn.min()>0 and _ok(Tn.min(),_T2.subs(_num),1e-5) and _ok(Tn.max(),_T2.subs(_num),1e-5)      # 張力は一定で、たるまない
_f0=f(0,s0); assert _ok(np.hypot(_f0[6],_f0[7]),_aB.subs(_num),1e-5)
