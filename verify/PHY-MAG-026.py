# PHY-MAG-026 調和型中心力＋一様磁場：2つの円運動の角速度・回転系・静かに放した粒子の軌道
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,k,q,B,w=sp.symbols('m k q B omega',positive=True)
# clockwise (viewed from +z, B along +z, q>0): Lorentz inward
w1=sp.solve(sp.Eq(m*w**2,k+q*B*w),w); w2=sp.solve(sp.Eq(m*w**2,k-q*B*w),w)
w1=[r for r in w1 if r.subs({m:1,q:1,B:1,k:2})>0][0]; w2=[r for r in w2 if r.subs({m:1,q:1,B:1,k:2})>0][0]
print('cw',w1,' ccw',w2)
print('diff',sp.simplify(w1-w2),' prod',sp.simplify(w1*w2),' mean',sp.simplify((w1+w2)/2))
# numeric: m=q=B=1 -> wc=1 ; k=2 (=> w1=2, w2=1)
mm,qq,BB,kk=1.0,1.0,1.0,2.0
print('w1,w2 numeric', float(w1.subs({m:1,q:1,B:1,k:2})), float(w2.subs({m:1,q:1,B:1,k:2})))
def f(t,y):
    x,yy,vx,vy=y
    ax=(-kk*x+qq*(vy*BB))/mm; ay=(-kk*yy-qq*(vx*BB))/mm
    return [vx,vy,ax,ay]
r0=1.0
s=solve_ivp(f,[0,2*np.pi*3],[r0,0,0,0],rtol=1e-11,atol=1e-13,dense_output=True,max_step=0.001)
r=np.hypot(s.y[0],s.y[1]); sp_=np.hypot(s.y[2],s.y[3])
print('rmin num',r.min(),' theory 1/3')
i=np.argmin(r[s.t<2]); print('first rmin time',s.t[s.t<2][i],' theory pi/(2w\')=',np.pi/(2*1.5))
# stops (speed zero) in one period 2pi/wc
tt=s.t[(s.t>0.01)&(s.t<2*np.pi+0.01)]; vv=sp_[(s.t>0.01)&(s.t<2*np.pi+0.01)]
from scipy.signal import argrelmin
mins=[j for j in argrelmin(vv)[0] if vv[j]<1e-3]; print('stops in one period:',len(mins),'times',tt[mins])
yend=s.sol(2*np.pi); print('state after 2pi',yend)
# general r_min formula check with k=3
kk=3.0
s=solve_ivp(f,[0,40],[r0,0,0,0],rtol=1e-11,atol=1e-13,max_step=0.002)
wc=1; wp=np.sqrt(kk+0.25)
print('k=3 rmin num',np.hypot(s.y[0],s.y[1]).min(),' theory',0.5/wp)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
_t,_W,_x=sp.symbols('t W x',real=True); _r0,_a1,_a2,_o1,_o2,_op=sp.symbols("r_0 a_1 a_2 omega_1 omega_2 omega'",positive=True)
def _eom(p):                              # m a − (−k r + q v×B)（B は +z、外積の成分で）
    _P=sp.Matrix([p[0],p[1],0]); _v=_P.diff(_t); return (m*_v.diff(_t)+k*_P-q*_v.cross(sp.Matrix([0,0,B])))[:2]
_cw=lambda R,o: sp.Matrix([R*sp.cos(o*_t),-R*sp.sin(o*_t)]); _cc=lambda R,o: sp.Matrix([R*sp.cos(o*_t),R*sp.sin(o*_t)])      # 上から見て時計回り・反時計回り
def _om(c):                               # 円運動が運動方程式を満たす正の角速度（t=0 の x 成分）
    _r=[s_ for s_ in sp.solve(_eom(c(_r0,w))[0].subs(_t,0),w) if s_.subs({m:1,q:1,B:1,k:3})>0]; assert len(_r)==1; return _r[0]
_w1,_w2=_om(_cw),_om(_cc)
assert all(sp.simplify(e)==0 for c,o in ((_cw,_w1),(_cc,_w2)) for e in _eom(c(_r0,o))) and not (_w1.has(_r0) or _w2.has(_r0))
_Om=sp.solve(sp.expand((_o1-_W)**2-(_o2+_W)**2),_W); assert len(_Om)==1; _Om=_Om[0]  # |ω1−Ω|=|ω2+Ω| の解はこれだけ
_pos=_cw(_a1,_o1)+_cc(_a2,_o2)
_sol=sp.solve([_pos[0].subs(_t,0)-_r0,_pos.diff(_t)[1].subs(_t,0)],[_a1,_a2],dict=True)[0]                                   # t=0 で (r0,0)、速度 0
def _drop(s,kk_,n=1.0):                   # 静かに放した小球の数値積分（n：T0=2πm/qB の何倍まで）
    _f=lambda tt,y:[y[2],y[3],(-kk_*y[0]+s[q]*y[3]*s[B])/s[m],(-kk_*y[1]-s[q]*y[2]*s[B])/s[m]]
    _e=lambda tt,y: y[0]*y[2]+y[1]*y[3]
    _e.direction=1                        # O からの距離の極小
    return solve_ivp(_f,[0,n*2*np.pi*s[m]/(s[q]*s[B])],[s[_r0],0,0,0],events=_e,rtol=1e-12,atol=1e-14,dense_output=True)
_ke=sp.solve(sp.Eq(_op,(_w1+_w2)/2),k)[0]                                            # ω' から k
def _near(s):                             # 初めて距離が最小になる時刻と距離（極小はどれも同じ大きさ）
    _S=_drop(s,float(_ke.subs(s)),2.0); _i=[i for i,T_ in enumerate(_S.t_events[0]) if T_>1e-6]; _d=[np.hypot(*_S.y_events[0][i][:2]) for i in _i]
    assert np.ptp(_d)<1e-8*s[_r0] and np.hypot(*_S.sol(np.linspace(0,_S.t[-1],20001))[:2]).min()>_d[0]*(1-1e-9)
    return _S.t_events[0][_i[0]],_d[0]
_vals=[{m:.7,q:1.3,B:2.1,k:3.4,_r0:1.6}, {m:1.9,q:.8,B:1.4,k:.55,_r0:.45}]
for _s in _vals: _s.update({_o1:float(_w1.subs(_s)),_o2:float(_w2.subs(_s))}); _s[_op]=(_s[_o1]+_s[_o2])/2
# (5) k=2q²B²/m
_T0=lambda s: 2*np.pi*s[m]/(s[q]*s[B])
def _five(s):
    _S=_drop(s,2*s[q]**2*s[B]**2/s[m],1.02); _T=_T0(s); _tt=np.linspace(0,1.02*_T,40801); _y=_S.sol(_tt); _sp=np.hypot(_y[2],_y[3]); _vm=_sp.max(); _rr=np.hypot(_y[0],_y[1])
    _z=[j for j in range(1,len(_tt)-1) if _sp[j]<=_sp[j-1] and _sp[j]<_sp[j+1] and _sp[j]<1e-3*_vm]                         # 0<t≦T で止まる時刻
    _dev=np.hypot(_rr*0+_y[0]-s[_r0],_y[1])/s[_r0]+_sp/_vm                             # 初めの状態からのずれ
    _bk=[_tt[j] for j in range(1,len(_tt)-1) if _dev[j]<=_dev[j-1] and _dev[j]<_dev[j+1] and _dev[j]<1e-3]
    assert abs(_vm**2-2*s[q]**2*s[B]**2/s[m]**2*(s[_r0]**2-_rr[_sp.argmax()]**2))<1e-8*_vm**2 and abs(_rr[_sp.argmax()]-_rr.min())<1e-6*s[_r0]     # エネルギー保存、最速点は最も近い点
    assert np.allclose([_rr[j] for j in _z],s[_r0],rtol=1e-6)
    return len(_z),_rr.min(),_vm,_bk[0]
check(__file__, [('1','ω_1',_w1), ('1','ω_2',_w2), ('2','ω_1-ω_2',_w1-_w2), ('2','ω_1ω_2',_w1*_w2), ('4','a_1',_sol[_a1]), ('4','a_2',_sol[_a2]),
      ('4','r_min',lambda s:_near(s)[1]), ('4','t_1',lambda s:_near(s)[0]), ('5','速さが0になる回数',lambda s:_five(s)[0]), ('5','r_min',lambda s:_five(s)[1]), ('5','速さの最大値',lambda s:_five(s)[2])], vals=_vals)
_tex=[('3 Ω',lambda s:_Om.subs(s),q*B/(2*m)), ('3 ω\'',lambda s:abs(_o1-_Om).subs(s),sp.sqrt(k/m+q**2*B**2/(4*m**2))), ('5 T',lambda s:_five(s)[3],2*sp.pi*m/(q*B))]
for _n,_c,_f in _tex:                     # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),_c(_s)), _n
assert _five(_vals[0])[3]>.999*_T0(_vals[0])                                          # T より短い周期は無い
