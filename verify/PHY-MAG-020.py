# Crossed E (+y) and B (+z) between plates; particle launched along x with velocity u (u<w)
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,q,B,V,d,u=sp.symbols('m q B V d u',real=True)
E=V/d; w=E/B
t=sp.symbols('t',real=True); Om=q*B/m
# analytic solution: drift frame circle
x=w*t+(u-w)*sp.sin(Om*t)/Om
y=(w-u)*(1-sp.cos(Om*t))/Om
vx=sp.diff(x,t); vy=sp.diff(y,t)
# check EOM: m ax = q vy B ; m ay = qE - q vx B
print('EOM x:',sp.simplify(m*sp.diff(vx,t)-q*vy*B), ' EOM y:',sp.simplify(m*sp.diff(vy,t)-(q*E-q*vx*B)))
print('ymax=',sp.simplify(y.subs(t,sp.pi/Om)),' x at T=',sp.simplify(x.subs(t,2*sp.pi/Om)))
vtop=sp.simplify(vx.subs(t,sp.pi/Om)); print('v at top=',vtop)
print('energy check:',sp.simplify(m*vtop**2/2-m*u**2/2-q*E*2*m*(w-u)/(q*B)))
# not hit P2 condition, s = -u backward speed
s=sp.symbols('s',positive=True)
print('hit if s >',sp.solve(sp.Eq(2*m*(w+s)/(q*B),d),s))
# reverse: u=-w just touches P2 -> q/m
k=sp.symbols('k',positive=True)  # k=q/m
print('q/m =',sp.solve(sp.Eq(2*(2*w)/(k*B),d),k))
# numeric integration check
mm,qq,BB,VV,dd=1.0,2.0,1.5,3.0,4.0; ww=VV/dd/BB
for uu in [0.0,-ww,0.3*ww]:
    f=lambda t,Y:[Y[2],Y[3],qq*Y[3]*BB/mm,(qq*VV/dd-qq*Y[2]*BB)/mm]
    T=2*np.pi*mm/(qq*BB)
    sol=solve_ivp(f,[0,T],[0,0,uu,0],rtol=1e-11,atol=1e-12,dense_output=True)
    ts=np.linspace(0,T,20001);Y=sol.sol(ts)
    print('u=%.3f: ymax num=%.6f th=%.6f ; x(T) num=%.6f th=%.6f ; ymin=%.2e'%(uu,Y[1].max(),2*mm*(ww-uu)/(qq*BB),Y[0,-1],ww*T,Y[1].min()))
# (4) u=-w: most negative x
uu=-ww; T=2*np.pi*mm/(qq*BB)
f=lambda t,Y:[Y[2],Y[3],qq*Y[3]*BB/mm,(qq*VV/dd-qq*Y[2]*BB)/mm]
sol=solve_ivp(f,[0,T],[0,0,uu,0],rtol=1e-11,atol=1e-12,dense_output=True)
ts=np.linspace(0,T,200001);Y=sol.sol(ts)
Om=qq*BB/mm
print('xmin num=%.6f th=%.6f'%(Y[0].min(),(ww/Om)*(np.pi/3-np.sqrt(3))))
print('return velocity at T: vx=%.6f vy=%.2e (launch u=%.3f)'%(Y[2,-1],Y[3,-1],uu))
# touching condition check: q/m = 4V/(B d)^2 with u=-w -> ymax=d
k=4*VV/(BB*dd)**2; m2=1.0; q2=k*m2
f2=lambda t,Y:[Y[2],Y[3],q2*Y[3]*BB/m2,(q2*VV/dd-q2*Y[2]*BB)/m2]
s2=solve_ivp(f2,[0,2*np.pi*m2/(q2*BB)],[0,0,-ww,0],rtol=1e-11,atol=1e-12,dense_output=True)
print('touch: ymax=%.6f d=%.6f'%(s2.sol(np.linspace(0,2*np.pi*m2/(q2*BB),100001))[1].max(),dd))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
_w,_Y=sp.symbols('w Y',real=True); _vxs,_vys=sp.symbols('v_xs v_ys',real=True)
_F=(q*sp.Matrix([0,E,0])+q*sp.Matrix([_vxs,_vys,0]).cross(sp.Matrix([0,0,B])))       # 力（外積の成分）
assert sp.simplify(_F[0]-q*_vys*B)==0 and sp.simplify(_F[1]-(q*E-q*_vxs*B))==0 and _F[2]==0
_vxY=u+q*B*_Y/m                                                                      # m dvx/dt = qB dy/dt の積分
_ytop=[r for r in sp.solve(sp.Eq(m*_vxY**2/2-m*u**2/2,q*E*_Y),_Y) if r!=0][0]        # 最高点（vy=0）でのエネルギー保存
_ytw=sp.simplify(_ytop.subs(V,_w*B*d))
_Ktop=sp.simplify(m*_vxY.subs(_Y,_ytop)**2/2).subs(V,_w*B*d)
_k=sp.symbols('_k',positive=True); _kq=sp.solve(sp.Eq(_ytop.subs(u,-w).subs(q,_k*m),d),_k)[0]
_ph=sp.symbols('_ph',positive=True); _dx=sp.simplify(vx.subs(u,-w).subs(t,_ph*m/(q*B)))                        # φ=qBt/m
_xm=sp.simplify(x.subs(u,-w).subs(t,min(sp.solveset(_dx,_ph,sp.Interval(0,2*sp.pi)))*m/(q*B)))                  # 初めて dx/dt=0 となる時刻
_vals=[{m:.7,q:1.3,B:2.1,V:3.7,d:1.9,u:-.6}, {m:1.9,q:.8,B:1.4,V:2.2,d:2.7,u:.25}]
for _s in _vals: _s[_w]=_s[V]/(_s[B]*_s[d]); assert _s[u]<_s[_w]
check(__file__, [('2','y_max',_ytw), ('4','xの最小値',_xm), ('5','運動エネルギー',_Ktop), ('5','比電荷',_kq)], vals=_vals)
def _go(s,u0,n=1.0):                      # 運動方程式の数値積分（P2 は無いものとして n 周期）
    _a=lambda tt,z:[z[2],z[3],s[q]*z[3]*s[B]/s[m],(s[q]*s[V]/s[d]-s[q]*z[2]*s[B])/s[m]]
    _e=lambda tt,z: z[3]
    _e.direction=1                        # vy が負から正へ：y の極小
    return solve_ivp(_a,[0,n*2*np.pi*s[m]/(s[q]*s[B])],[0,0,u0,0],events=_e,rtol=1e-11,atol=1e-13,dense_output=True)
_num=[]
for _s in _vals:
    _T=2*np.pi*_s[m]/(_s[q]*_s[B]); _tt=np.linspace(0,_T,4001); _x1=[]
    for _u in (_s[u],0,-_s[_w],-3*_s[_w],.8*_s[_w]):
        _r=_go(_s,_u,1.2); _j=[i for i,_te in enumerate(_r.t_events[0]) if _te>1e-3*_T][0]; _ze=_r.y_events[0][_j]
        assert _r.sol(_tt[5:-5])[1].min()>0 and abs(_ze[1])<1e-8     # 初めて y=0 に戻る（途中では y>0）
        _x1.append(_ze[0])
        if _u==_s[u]: _back=_ze
    assert np.ptp(_x1)<1e-7                                          # x_1 は u によらない
    # 速さ w の観測者から見た軌道：中心からの距離が一定
    _z=_go(_s,_s[u]).sol(_tt); _X=_z[0]-_s[_w]*_tt; _cx,_cy=(_X.max()+_X.min())/2,(_z[1].max()+_z[1].min())/2
    _R=np.hypot(_X-_cx,_z[1]-_cy); assert np.ptp(_R)<1e-5
    assert _ok(_z[1].max(),_ytw.subs(_s)) and _ok(_go(_s,-_s[_w]).sol(_tt)[0].min(),_xm.subs(_s),1e-5)
    _num.append(dict(R=_R.mean(),cx=_cx,cy=_cy,x1=_x1[0],vx=_back[2],vy=_back[3],dK=.5*_s[m]*(np.hypot(*_z[2:,2000])**2-_s[u]**2),W=_s[q]*_s[V]/_s[d]*_z[1].max()))
    _sc=_s[q]*_s[B]*_s[d]/(2*_s[m])-_s[V]/(_s[B]*_s[d])              # (2) 当たらない条件の走査
    for _c in (.01,.3,.9,.999,1.001,1.2,3): assert (_go(_s,-_c*_sc).sol(_tt)[1].max()<_s[d])==(_c<1), _c
_sv=sp.solve(sp.Eq(_ytop.subs(u,-s),d),s)[0]
_tex=[('1 半径','R',m*(_w-u)/(q*B)), ('1 中心x','cx',0), ('1 中心y','cy',m*(_w-u)/(q*B)), ('2 s の上限',_sv,q*B*d/(2*m)-V/(B*d)), ('3 x1','x1',2*sp.pi*m*V/(q*B**2*d)),
      ('3 vx','vx',u), ('3 vy','vy',0), ('5 差','dK',2*m*_w*(_w-u)), ('5 仕事','W',2*m*_w*(_w-u))]
for _n,_c,_f in _tex:                     # 記述欄の式（名前、計算、答え）
    for _s,_q in zip(_vals,_num): assert _ok(sp.sympify(_f).subs(_s),_q[_c] if isinstance(_c,str) else _c.subs(_s)), _n
