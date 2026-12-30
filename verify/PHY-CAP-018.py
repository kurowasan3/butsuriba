# K20132-1 verification
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
Q,q,e0,S,d,dd,m,g,k,t=sp.symbols('Q q epsilon0 S d Delta m g k t',positive=True)
# (1) force at fixed charge via energy
W=lambda x: Q**2*x/(2*e0*S)
F=sp.simplify((W(d+dd)-W(d))/dd); print('(1) F =',F)
F1=Q**2/(2*e0*S); F2=q**2/(2*e0*S)
T0=sp.symbols('T0')
sol=sp.solve([sp.Eq(F1,m*g+T0), sp.Eq(T0,m*g+F2)],[Q,T0],dict=True)[0]
print('(2) Q=',sp.simplify(sol[Q]),' T0=',sol[T0],' ext=',sol[T0]/k)
# (3)(4) ODE: xA,xB displacements (up +) from initial, after B neutralized
w=sp.sqrt(2*k/m)
xA=sp.Function('xA'); xB=sp.Function('xB')
T=lambda: sol[T0]-k*(xA(t)-xB(t))   # tension (spring between, A above B): A up -> spring longer
# A above: spring extension increases when xB decreases or xA increases? spring hangs from A down to B: length = (yA - yB); extension up when xA - xB increases
Ten = sol[T0] + k*(xA(t)-xB(t))
eqs=[sp.Eq(m*xA(t).diff(t,2), F1.subs(Q,sol[Q]) - m*g - Ten), sp.Eq(m*xB(t).diff(t,2), Ten - m*g)]
s=sp.dsolve(eqs,[xA(t),xB(t)],ics={xA(0):0,xB(0):0,xA(t).diff(t).subs(t,0):0,xB(t).diff(t).subs(t,0):0})
xa=sp.simplify(s[0].rhs); xb=sp.simplify(s[1].rhs)
print('xA =',xa); print('xB =',xb)
claimA = F2*t**2/(4*m) - F2/(4*k)*(1-sp.cos(w*t))
print('check xA:',sp.simplify(sp.expand_complex(xa-claimA).rewrite(sp.cos)))
aA=sp.simplify(xa.diff(t,2)); print('aA=',sp.simplify(aA.rewrite(sp.cos)), ' claim (F2/2m)(1-cos):', sp.simplify((aA-(F2/(2*m))*(1-sp.cos(w*t))).rewrite(sp.cos)))
Tt=sp.simplify((sol[T0]+k*(xa-xb)).rewrite(sp.cos)); print('Tension(t)=',Tt)
Tp=2*sp.pi/w
print('(5) d=',sp.simplify(xa.subs(t,Tp)), ' vA=',sp.simplify(xa.diff(t).subs(t,Tp)))
# numeric check with solve_ivp
vals={m:0.2,g:9.8,k:50.0,e0:8.85e-12,S:0.01,q:3e-6}
F2n=float(F2.subs(vals)); T0n=float(sol[T0].subs(vals)); F1n=float(F1.subs(Q,sol[Q]).subs(vals))
mn,kn,gn=0.2,50.0,9.8
def f(tt,y):
    xa_,xb_,va,vb=y; Te=T0n+kn*(xa_-xb_)
    return [va,vb,(F1n-mn*gn-Te)/mn,(Te-mn*gn)/mn]
wn=np.sqrt(2*kn/mn); Tpn=2*np.pi/wn
r=solve_ivp(f,[0,Tpn],[0,0,0,0],rtol=1e-11,atol=1e-14,dense_output=True)
print('numeric xA(T)=',r.y[0,-1],' formula=',np.pi**2*F2n/(2*kn),' vA=',r.y[2,-1],' formula=',np.pi*F2n/np.sqrt(2*mn*kn))
ts=np.linspace(0,Tpn,2000); Y=r.sol(ts)
print('min vA over (0,T]=',Y[2,1:].min(),' min tension=',(T0n+kn*(Y[0]-Y[1])).min(),' mg=',mn*gn)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_x,_s=sp.symbols('x _s',positive=True); _y=sp.Function('y')
_vals=[{Q:1.7,q:.83,e0:.41,S:1.3,m:.37,g:9.8,k:5.3,t:.29,_x:.6}, {Q:.52,q:2.1,e0:1.9,S:.44,m:1.6,g:9.8,k:2.2,t:1.7,_x:1.4}]
_U=sp.integrate(e0*(Q/(e0*S))**2/2*S,(_s,0,_x)); _F1=sp.diff(_U,_x); _F2=_F1.subs(Q,q)     # 電場のエネルギーの和，電荷一定での dU/dx
_e=sp.symbols('_e'); _z=sp.solve([_F1-m*g-k*_e,k*_e-m*g-_F2],[_e,Q],dict=True); assert len(_z)==1; _z=_z[0]   # A，B のつり合い
_F=sp.simplify(_F1.subs(Q,_z[Q])); _T0=k*_z[_e]
_acm=sp.simplify((_F-2*m*g)/(2*m))
_rel=sp.dsolve(sp.Eq(m*_y(t).diff(t,2),_F-2*(_T0+k*_y(t))),_y(t),ics={_y(0):0,_y(t).diff(t).subs(t,0):0}).rhs   # 伸びの変化 xA−xB
_xA=_acm*t**2/2+_rel/2; _vA=sp.diff(_xA,t); _aA=sp.diff(_vA,t); _T=_T0+k*_rel
_t1=2*sp.pi/sp.sqrt(-sp.simplify(sp.diff(_rel,t,3)/sp.diff(_rel,t)))        # 相対運動の1周期（下で数値積分の時刻とも比べる）
check(__file__, [('1','静電エネルギー',_U), ('1','F_1',_F1), ('2','ばねの伸び',_z[_e]), ('2','Q',_z[Q]), ('5','d',_xA.subs(t,_t1)), ('5','Aの速さ',_vA.subs(t,_t1))], vals=_vals)
_w=sp.sqrt(2*k/m); _a0=q**2/(4*e0*S*m)
_tex=[('3 重心の加速度',_acm,_a0), ('3 張力の最大',_T.subs(t,0),m*g+q**2/(2*e0*S)), ('3 張力の最小',_T.subs(t,_t1/2),m*g),
      ('4 aA',_aA,_a0*(1-sp.cos(_w*t))), ('4 vA',_vA,_a0*(t-sp.sin(_w*t)/_w))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _v in _vals: assert _ok(sp.sympify(_f).subs(_v),sp.N(sp.sympify(_c).subs(_v))), _n
for _v in _vals:                         # 運動方程式を直接積分：最大・最小，上向きだけに動くこと，はじめの長さに戻る時刻，エネルギー
    _N=lambda a: float(sp.N(a.subs(_v)))
    _f1,_t0,_p,_m,_k,_g=_N(_F),_N(_T0),_N(_t1),_N(m),_N(k),_N(g)
    _r=solve_ivp(lambda s,y:[y[2],y[3],(_f1-_m*_g-_t0-_k*(y[0]-y[1]))/_m,(_t0+_k*(y[0]-y[1])-_m*_g)/_m],[0,1.3*_p],[0]*4,rtol=1e-10,atol=1e-12,dense_output=True,
                 events=lambda s,y:y[2]-y[3])
    _ss=np.linspace(0,1.3*_p,4001); _Y=_r.sol(_ss); _ten=_t0+_k*(_Y[0]-_Y[1])
    assert _ok(_ten.max(),_m*_g+_N(_F2),1e-6) and _ok(_ten.min(),_m*_g,1e-5) and (_Y[2]>-1e-9).all() and (_Y[3]>-1e-9).all()
    _ev=[s for s in _r.t_events[0] if s>1e-3*_p]; assert _ok(_ev[1],_p,1e-6)              # 縮みきった後，初めてもとの長さに戻る
    _in=(_ss>.01*_p)&(_ss<.99*_p); assert (_Y[0]-_Y[1])[_in].max()<0                      # それより前には戻らない
    _yy=_r.sol(_p); _d=_N(_xA.subs(t,_t1)); assert _ok(_yy[0],_d) and _ok(_yy[2],_N(_vA.subs(t,_t1))) and _Y[0][_ss<.999*_p].max()<_d
    assert _ok(_m*(_yy[2]**2+_yy[3]**2)/2,_f1*_yy[0]-_m*_g*(_yy[0]+_yy[1]),1e-6)          # t1 での運動エネルギー＝引力と重力の仕事
