# N35-1: cylinder radius A (axis O at origin) with cylindrical cavity radius b, axis O'(d,0); uniform current density J (+z), total I.
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
A,b,d=1.0,0.35,0.45; I=1.0; J=I/(np.pi*(A**2-b**2))
# numeric superposition of filaments on fine polar-ish grid: H = sum dI/(2 pi r) phi-hat
n=1600; xs=np.linspace(-A,A,n); dx=xs[1]-xs[0]
X,Y=np.meshgrid(xs,xs); mask=(X**2+Y**2<=A**2)&((X-d)**2+Y**2>=b**2)
px,py=X[mask],Y[mask]; dI=J*dx*dx
def H(x,y):
    rx,ry=x-px,y-py; r2=rx**2+ry**2
    return np.array([np.sum(-ry/r2),np.sum(rx/r2)])*dI/(2*np.pi)
print('theory H inside cavity: (0, J d/2)=',(0,J*d/2))
for pt in [(d,0),(d+0.2,0.1),(d-0.25,-0.1),(d,0.3)]:
    print(pt,H(*pt))
# symbolic: H_full(r)=J r/2 (r<A) ; H_cav = (J/2) z x (r - r') = (J/2) z x d
Jj,dd,x,y=sp.symbols('J d x y')
Hf=sp.Matrix([-y,x])*Jj/2; Hh=-sp.Matrix([-y,x-dd])*Jj/2
print('symbolic cavity field:',sp.simplify(Hf+Hh).T)
# particle: q,m, B=mu0 H yhat uniform, start at O'(d,0,0) velocity v zhat. orbit in x-z plane; max x-deviation 2 m v/(qB)
q,m,Bc,v=1.0,1.0,2.0,1.0
def rhs(t,u):
    vel=u[3:]; F=q*np.cross(vel,[0,Bc,0])/m
    return np.concatenate([vel,F])
s=solve_ivp(rhs,[0,2*np.pi*m/(q*Bc)],[d,0,0,0,0,v],rtol=1e-10,atol=1e-12,dense_output=True)
print('min x =',s.y[0].min(),' expected d-2mv/qB=',d-2*m*v/(q*Bc),' max z=',s.y[2].max(),' expected mv/qB=',m*v/(q*Bc))
print('back to start after T:',s.y[:3,-1])

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_a,_b,_d,_I,_i,_l,_mu,_j,_r,_s,_m,_q,_v=sp.symbols('a b d I i l mu0 j r s m q v',positive=True)
_Hr=sp.integrate(_j*2*sp.pi*_s,(_s,0,_r))/(2*sp.pi*_r)        # 内側を貫く電流/円周
_jI=_I/(sp.integrate(2*sp.pi*_s,(_s,0,_a))-sp.integrate(2*sp.pi*_s,(_s,0,_b)))
_vals=[{_a:1.3,_b:.41,_d:.67,_I:2.3,_i:.7,_l:1.9,_mu:1.7,_j:.83,_r:.52,_m:.6,_q:1.4}, {_a:2.1,_b:1.05,_d:.38,_I:5.2,_i:1.6,_l:.45,_mu:.9,_j:2.7,_r:1.13,_m:1.9,_q:.8}]
check(__file__, [('1','H',_Hr), ('1','j',_jI)], vals=_vals)
_Hc=(sp.simplify(Hf+Hh)).subs({Jj:_jI,dd:_d}); assert not _Hc.free_symbols&{x,y}      # (2) 位置によらない
for _pt in [(d,0),(d+.2,.1),(d-.25,-.1),(d,.3)]: _h=H(*_pt); assert abs(_h[0])<2e-5 and _ok(_h[1],J*d/2,2e-4)      # 細い電流に分けた和とも一致
_By=_mu*_Hc[1]; assert _Hc[0]==0
_Fw=_i*_l*sp.Matrix([0,0,1]).cross(sp.Matrix([0,_By,0])); assert _Fw[1]==0 and _Fw[2]==0      # (3) −x 向き
def _orb(_c,_v0):                                             # (4) 入射点に戻るまで積分：壁までの最大の距離、戻る時刻、z の最大
    _w=float((_q*_By/_m).subs(_c)); _T0=20/_w
    _f=lambda t,u: np.concatenate([u[3:],_w*np.cross(u[3:],[0,1,0])])
    _e=lambda t,u: u[2]; _e.direction=1                       # z が下から 0 に戻る
    _S=solve_ivp(_f,[0,_T0],[0,0,0,0,0,_v0],events=_e,rtol=1e-11,atol=1e-13,max_step=.01/_w)
    _t=[t for t in _S.t_events[0] if t>1e-6/_w][0]; _u=_S.y_events[0][list(_S.t_events[0]).index(_t)]
    _k=_S.t<=_t; assert np.abs(_u[:3]).max()<1e-7*_v0/_w and _S.y[0].max()<1e-9 and np.abs(_S.y[1]).max()<1e-12
    return np.hypot(_S.y[0][_k],_S.y[1][_k]).max(),_t,_S.y[2][_k].max()
_K=_mu*_q*_I*_d
_rows=[]
for _c in _vals:
    _w=float((_q*_By/_m).subs(_c)); _bn=_c[_b]
    _vm=brentq(lambda u: _orb(_c,u)[0]-_bn,.1*_bn*_w,2*_bn*_w,xtol=1e-6*_bn*_w)
    assert all((_orb(_c,k*_vm)[0]<_bn)==(k<1) for k in (.05,.5,.99,1.01,1.5,4))      # この速さより小さいときだけ壁に当たらない
    _vn=.73*_vm; _R,_T,_z=_orb(_c,_vn); _c=dict(_c); _c[_v]=_vn
    _rows.append((_c,{'4 v':_vm,'4 時間':_T,'4 距離':_z,'2 強さ':_Hc[1].subs(_c),'3 力':-_Fw[0].subs(_c)}))
_tex=[('2 強さ','2 強さ',_I*_d/(2*sp.pi*(_a**2-_b**2))), ('3 力','3 力',_mu*_i*_I*_d*_l/(2*sp.pi*(_a**2-_b**2))),
      ('4 v','4 v',_K*_b/(4*sp.pi*_m*(_a**2-_b**2))), ('4 時間','4 時間',4*sp.pi**2*_m*(_a**2-_b**2)/_K), ('4 距離','4 距離',2*sp.pi*_m*_v*(_a**2-_b**2)/_K)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s0,_g in _rows: assert _g[_c]>0 and _ok(_f.subs(_s0),_g[_c],1e-4), _n
print('PHY-MAG-002：記述欄の式',len(_tex),'個と一致')
